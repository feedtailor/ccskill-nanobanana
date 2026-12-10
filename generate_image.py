#!/usr/bin/env python3
"""
ccskill-nanobanana 画像生成スクリプト

Google Nano Banana シリーズ（Gemini Image API）を使用して画像を生成します。
- Nano Banana 3 (gemini-nano-banana-3): 既定。最大 8K。思考の深さを minimal / medium / high から選べる。
  透過背景、編集できる SVG、拡大、マスクによる部分編集に対応
- Nano Banana 2 Lite (gemini-3.1-flash-lite-image): 高速・低コスト（1K のみ）
- Nano Banana Pro (gemini-3-pro-image): 高品質・高解像度（最大 4K）

使用方法:
    python generate_image.py "プロンプト" [--model nb3|lite|pro] [--resolution 1K] [--aspect 1:1]
    python generate_image.py "プロンプト" --resolution 8K --thinking high
    python generate_image.py "ロゴ" --background transparent
    python generate_image.py "イベントのポスター" --task svg
    python generate_image.py --task upscale --reference small.png --resolution 4K
    python generate_image.py "空を夕焼けに" --reference photo.png --mask mask.png
    python generate_image.py "背景を変更" --reference original.png
    python generate_image.py "シンプルなアイコン" --model lite

環境変数:
    GEMINI_API_KEY: Google AI Studio で取得したAPIキー
    （.env ファイルに記載可能）
"""

import argparse
import io
import json
import os
import shutil
import sys
import uuid
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types
from PIL import Image, ImageOps

# このスクリプトと同じディレクトリの .env を読み込む
_script_dir = Path(__file__).parent
load_dotenv(_script_dir / ".env")

# デフォルト値
DEFAULT_MODEL = "nb3"
DEFAULT_ASPECT_RATIO = "16:9"
DEFAULT_OUTPUT_DIR = "./generated_images"

# モデルエイリアスからモデルIDへのマッピング
MODEL_ALIASES = {
    "lite": "gemini-3.1-flash-lite-image",  # Nano Banana 2 Lite
    "pro": "gemini-3-pro-image",  # Nano Banana Pro
    "nb3": "gemini-nano-banana-3",  # Nano Banana 3
}

# モデルIDごとの対応解像度（未掲載のモデルIDはバリデーションしない）
MODEL_RESOLUTIONS = {
    "gemini-3.1-flash-lite-image": ["1K"],
    "gemini-3-pro-image": ["1K", "2K", "4K"],
    "gemini-nano-banana-3": ["1K", "2K", "4K", "8K"],
}

# モデルIDごとのデフォルト解像度
MODEL_DEFAULT_RESOLUTION = {
    "gemini-3.1-flash-lite-image": "1K",
    "gemini-3-pro-image": "2K",
    "gemini-nano-banana-3": "1K",
}
FALLBACK_RESOLUTION = "1K"

# --thinking で指定できる思考の深さ
THINKING_LEVELS = ["minimal", "medium", "high"]

# モデルIDごとに指定できる思考の深さ（空リストは指定不可。未掲載のモデルIDは検証しない）
MODEL_THINKING_LEVELS = {
    "gemini-3.1-flash-lite-image": ["minimal", "high"],
    "gemini-3-pro-image": [],
    "gemini-nano-banana-3": ["minimal", "medium", "high"],
}

# --background で指定できる背景
BACKGROUNDS = ["auto", "transparent", "opaque"]

# モデルIDごとに使える機能（未掲載のモデルIDは検証しない）
MODEL_FEATURES: dict[str, frozenset[str]] = {
    "gemini-3.1-flash-lite-image": frozenset(),
    "gemini-3-pro-image": frozenset(),
    "gemini-nano-banana-3": frozenset({"background", "task", "mask"}),
}

# 機能名とエラーメッセージに出すオプション名の対応
FEATURE_OPTIONS = {
    "background": "--background",
    "task": "--task",
    "mask": "--mask",
}

# --task の値と SDK の ImageTask の対応
TASKS = {
    "svg": types.ImageTask.SVG_LAYERING,  # 編集できるレイヤー付き SVG
    "upscale": types.ImageTask.UPSCALE,  # 入力画像の拡大
}

# マスク編集で編集対象としてバイト列のまま送る画像形式（Pillow の形式名 → MIME タイプ）
BASE_IMAGE_MIME = {
    "PNG": "image/png",
    "JPEG": "image/jpeg",
    "WEBP": "image/webp",
}
# 編集対象として受け付けるが、先頭の画像を PNG に変換して送る形式。
# MPO（iPhone の写真などで Pillow がこう判定する JPEG の拡張形式）は、API がそのまま受け付けるか
# 確かめられないため、マスクを使わない経路の SDK（pil_to_blob）と同じく PNG にする
PNG_CONVERTED_FORMATS = frozenset({"MPO"})
# EXIF の Orientation タグ。1 以外の編集対象は、表示どおりの向きにした画素を PNG にして送る
EXIF_ORIENTATION = 0x0112
# 画素の縦横が入れ替わる Orientation の値（90 度・270 度の回転を含むもの）
SWAPPED_ORIENTATIONS = frozenset({5, 6, 7, 8})

# 1回に送れる入力画像（参照画像とマスクの合計）の上限
MAX_INPUT_IMAGES = 14

# google-genai 3.0.0 で既定の API バージョンが v1 になった。
# Nano Banana 3 の新機能(透過・レイヤー・8K 等)は v1beta で提供されるため明示する
API_VERSION = "v1beta"
# 8K・レイヤー分解・SVG は数分かかるため、公式推奨の 300 秒以上にする(ミリ秒)
REQUEST_TIMEOUT_MS = 600_000

# MIMEタイプから拡張子へのマッピング
MIME_TO_EXT = {
    "image/png": ".png",
    "image/jpeg": ".jpg",
    "image/webp": ".webp",
    "image/svg+xml": ".svg",
}

# ギャラリーストア（全プロジェクト横断の生成画像蓄積先）
GALLERY_DIR_ENV = "CCSKILL_NANOBANANA_GALLERY_DIR"
DEFAULT_GALLERY_DIR = Path.home() / ".ccskill-nanobanana" / "gallery"


def resolve_model(model: str) -> str:
    """モデルエイリアス（nb3/lite/pro）をモデルIDに解決する。エイリアス以外はそのまま返す"""
    return MODEL_ALIASES.get(model, model)


def validate_resolution(model_id: str, resolution: str | None) -> str | None:
    """モデルと解像度の組み合わせを検証する。問題なければNone、問題があればエラーメッセージを返す"""
    supported = MODEL_RESOLUTIONS.get(model_id)
    if resolution is None or supported is None:
        # 未知のモデルIDは検証しない（新モデルを妨げないため）
        return None
    if resolution not in supported:
        return (
            f"モデル {model_id} は解像度 {resolution} に対応していません"
            f"（対応: {', '.join(supported)}）"
        )
    return None


def validate_thinking(model_id: str, thinking: str | None) -> str | None:
    """モデルと思考の深さの組み合わせを検証する。問題なければNone、問題があればエラーメッセージを返す"""
    if thinking is None:
        return None
    supported = MODEL_THINKING_LEVELS.get(model_id)
    if supported is None:
        # 未知のモデルIDは検証しない（新モデルを妨げないため）
        return None
    if not supported:
        return f"モデル {model_id} は思考の深さ（--thinking）の指定に対応していません"
    if thinking not in supported:
        return (
            f"モデル {model_id} は思考の深さ {thinking} に対応していません"
            f"（対応: {', '.join(supported)}）"
        )
    return None


def validate_feature(model_id: str, feature: str, value: object) -> str | None:
    """モデルが機能に対応しているかを検証する。value が None（未指定）なら検証しない"""
    if value is None:
        return None
    supported = MODEL_FEATURES.get(model_id)
    if supported is None:
        # 未知のモデルIDは検証しない（新モデルを妨げないため）
        return None
    if feature not in supported:
        return f"モデル {model_id} は {FEATURE_OPTIONS[feature]} の指定に対応していません"
    return None


def validate_inputs(
    prompt: str | None,
    task: str | None,
    mask: str | None,
    reference_images: list[str] | None,
    aspect_ratio: str | None,
    thinking: str | None = None,
) -> str | None:
    """プロンプト・タスク・マスク・参照画像・縦横比・思考の深さの組み合わせを検証する"""
    input_count = len(reference_images or []) + (1 if mask is not None else 0)
    if input_count > MAX_INPUT_IMAGES:
        return (
            f"参照画像とマスクは合わせて最大{MAX_INPUT_IMAGES}枚までです"
            f"（指定: {input_count}枚）"
        )
    if task == "upscale":
        if prompt is not None:
            return "--task upscale ではプロンプトを指定できません（画像だけを送ります）"
        if not reference_images:
            return "--task upscale では拡大する画像を --reference で1枚以上指定してください"
        if aspect_ratio is not None:
            return "--task upscale では --aspect を指定できません（入力画像の縦横比のまま拡大します）"
        if mask is not None:
            return "--task upscale では --mask を指定できません"
        if thinking is not None:
            return "--task upscale では --thinking を指定できません（拡大では思考の深さは効きません）"
    elif not prompt:
        return "プロンプトを指定してください"
    if task == "svg" and mask is not None:
        return "--task svg では --mask を指定できません"
    if mask is not None and not reference_images:
        return "--mask を使うときは、編集対象の画像を1枚目の --reference で指定してください"
    return None


def validate_mask(mask_path: str, base_path: str) -> str | None:
    """マスクが PNG で、編集対象（1枚目の参照画像）と同じ寸法であることを検証する"""
    if not Path(mask_path).exists():
        return f"マスク画像が見つかりません: {mask_path}"
    try:
        with Image.open(mask_path) as mask_image:
            mask_format, mask_size = mask_image.format, mask_image.size
        with Image.open(base_path) as base_image:
            base_format, base_size = base_image.format, displayed_size(base_image)
    except OSError as e:
        return f"画像を開けませんでした: {e}"
    if mask_format != "PNG":
        return f"--mask には PNG を指定してください（{mask_path} は {mask_format}）"
    if mask_size != base_size:
        return (
            f"マスクの寸法 {mask_size[0]}x{mask_size[1]} が、編集対象 {base_path} の寸法 "
            f"{base_size[0]}x{base_size[1]} と違います"
        )
    if base_format not in BASE_IMAGE_MIME and base_format not in PNG_CONVERTED_FORMATS:
        return (
            "マスク編集の編集対象は "
            f"{' / '.join([*BASE_IMAGE_MIME, *sorted(PNG_CONVERTED_FORMATS)])} にしてください"
            f"（{base_path} は {base_format}）"
        )
    return None


def exif_orientation(image: Image.Image) -> int:
    """EXIF の Orientation を返す（ないときは 1）"""
    return image.getexif().get(EXIF_ORIENTATION, 1)


def displayed_size(image: Image.Image) -> tuple[int, int]:
    """EXIF の向きを反映した、表示どおりの向きの寸法を返す"""
    width, height = image.size
    if exif_orientation(image) in SWAPPED_ORIENTATIONS:
        return height, width
    return width, height


def image_part_with_role(
    path: str, reference_type: types.ImageReferenceType
) -> types.Part:
    """画像ファイルを読み込み、マスク編集での役割（BASE_IMAGE / MASK）を付けた Part にする

    PNG / JPEG / WEBP はバイト列のまま送る。MPO と、EXIF の Orientation が 1 以外の画像は、
    表示どおりの向きにした（MPO は先頭の）画像を PNG に変換して送る
    """
    with Image.open(path) as image:
        if image.format in PNG_CONVERTED_FORMATS or exif_orientation(image) != 1:
            # 開いた直後は先頭の画像。exif_transpose は Orientation に従って回転・反転する
            displayed = ImageOps.exif_transpose(image)
            buffer = io.BytesIO()
            displayed.save(buffer, format="PNG")
            data, mime_type = buffer.getvalue(), "image/png"
        else:
            data, mime_type = Path(path).read_bytes(), BASE_IMAGE_MIME[image.format]
    return types.Part(
        inline_data=types.Blob(data=data, mime_type=mime_type),
        image_metadata=types.ImageMetadata(reference_type=reference_type),
    )


def normalize_mime(mime_type: str | None) -> str | None:
    """MIME タイプの `;` より前を小文字にして返す（空なら None）"""
    if not mime_type:
        return None
    return mime_type.split(";", 1)[0].strip().lower() or None


class ImageSaveError(Exception):
    """応答の画像の一部（または全部）を書き込めなかった。saved_paths は書き込めた画像のパス"""

    def __init__(self, message: str, saved_paths: list[str]):
        super().__init__(message)
        self.saved_paths = saved_paths


def describe_block_reason(response: types.GenerateContentResponse) -> str:
    """応答が空のときに、分かる範囲でブロックや停止の理由を文字列にする"""
    reasons = []
    feedback = response.prompt_feedback
    if feedback is not None and feedback.block_reason is not None:
        reasons.append(f"block_reason={feedback.block_reason.value}")
        if feedback.block_reason_message:
            reasons.append(feedback.block_reason_message)
    if response.candidates:
        candidate = response.candidates[0]
        if candidate.finish_reason is not None:
            reasons.append(f"finish_reason={candidate.finish_reason.value}")
        if candidate.finish_message:
            reasons.append(candidate.finish_message)
    return f"（{' / '.join(reasons)}）" if reasons else ""


def get_gallery_dir() -> Path:
    """ギャラリーストアのパスを解決する（環境変数で変更可能）"""
    env = os.environ.get(GALLERY_DIR_ENV)
    if env:
        return Path(env).expanduser()
    return DEFAULT_GALLERY_DIR


def load_index(gallery_dir: Path) -> dict:
    """index.json を読み込む。不在・破損時はストア内のサイドカーから再構築する"""
    index_path = gallery_dir / "index.json"
    if index_path.exists():
        try:
            index = json.loads(index_path.read_text(encoding="utf-8"))
            if isinstance(index, dict) and isinstance(index.get("entries"), list):
                return index
        except (json.JSONDecodeError, OSError):
            print("[Warning] index.json が破損しているため再構築します")

    # サイドカーJSONから再構築
    entries = []
    images_dir = gallery_dir / "images"
    if images_dir.exists():
        for sidecar in sorted(images_dir.glob("*.json")):
            image_name = sidecar.name[: -len(".json")]
            if not (images_dir / image_name).exists():
                continue
            try:
                meta = json.loads(sidecar.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                continue
            entries.append({**meta, "file": f"images/{image_name}"})
        entries.sort(key=lambda e: e.get("timestamp", ""))
    return {"entries": entries}


def store_in_gallery(image_path: Path, metadata: dict) -> Path:
    """画像とメタデータをギャラリーストアへコピーし index.json に追記する"""
    gallery_dir = get_gallery_dir()
    images_dir = gallery_dir / "images"
    images_dir.mkdir(parents=True, exist_ok=True)

    # 既存 index を先に読む（コピー後に読むと再構築時に自分自身を重複計上するため）
    index = load_index(gallery_dir)

    # 同名衝突時は連番サフィックスで一意化
    dest = images_dir / image_path.name
    counter = 1
    while dest.exists():
        dest = images_dir / f"{image_path.stem}_{counter}{image_path.suffix}"
        counter += 1

    shutil.copy2(image_path, dest)
    sidecar_dest = images_dir / (dest.name + ".json")
    sidecar_dest.write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    # index.json へ追記
    entry = {
        **metadata,
        "file": f"images/{dest.name}",
        "project_dir": str(Path.cwd()),
    }
    index["entries"].append(entry)
    index_path = gallery_dir / "index.json"
    index_path.write_text(
        json.dumps(index, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return dest


def build_metadata(
    prompt: str | None,
    model: str,
    model_id: str,
    resolution: str | None,
    aspect_ratio: str | None,
    reference_images: list[str] | None,
    mime_type: str,
    thinking_level: str | None = None,
    background: str | None = None,
    task: str | None = None,
    mask: str | None = None,
) -> dict:
    """生成条件を記録するメタデータを構築する"""
    metadata = {
        "model": model_id,
        "model_alias": model,
        "prompt": prompt,
        "resolution": resolution,
        "aspect_ratio": aspect_ratio,
        "reference_images": list(reference_images) if reference_images else [],
        "mime_type": mime_type,
        "timestamp": datetime.now().isoformat(timespec="seconds"),
    }
    if thinking_level is not None:
        metadata["thinking_level"] = thinking_level
    if background is not None:
        metadata["background"] = background
    if task is not None:
        metadata["task"] = task
    if mask is not None:
        metadata["mask"] = mask
    return metadata


def save_metadata(image_path: Path, metadata: dict) -> Path:
    """画像と同じフォルダに {画像名}.json としてメタデータを保存する"""
    sidecar_path = Path(str(image_path) + ".json")
    sidecar_path.write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return sidecar_path


def parse_args(args: list[str] | None = None) -> argparse.Namespace:
    """コマンドライン引数をパースする"""
    parser = argparse.ArgumentParser(
        description="Nano Banana (Gemini Image) APIで画像を生成します"
    )
    parser.add_argument(
        "prompt",
        type=str,
        nargs="?",
        default=None,
        help="画像生成のプロンプト（--task upscale のときは指定しない）"
    )
    parser.add_argument(
        "--model",
        type=str,
        default=DEFAULT_MODEL,
        help=(
            f"使用モデル: nb3 (Nano Banana 3。既定) / lite (Nano Banana 2 Lite。高速・低コスト) "
            f"/ pro (Nano Banana Pro。高品質) / 任意のモデルID (デフォルト: {DEFAULT_MODEL})"
        )
    )
    parser.add_argument(
        "--resolution",
        type=str,
        default=None,
        choices=["1K", "2K", "4K", "8K"],
        help=(
            "出力解像度。lite は 1K のみ、pro は 4K まで、nb3 は 8K まで "
            "(デフォルト: lite=1K, pro=2K, nb3=1K。--task 指定時は送らずに API の既定 2K に任せる)"
        )
    )
    parser.add_argument(
        "--thinking",
        type=str,
        default=None,
        choices=THINKING_LEVELS,
        help=(
            "思考の深さ。nb3 は minimal / medium / high、lite は minimal / high、"
            "pro は指定不可 (デフォルト: 指定せずモデルの既定に任せる)"
        )
    )
    parser.add_argument(
        "--background",
        type=str,
        default=None,
        choices=BACKGROUNDS,
        help=(
            "背景。transparent で透過 PNG を生成する。nb3 のみ対応 "
            "(デフォルト: 指定せずモデルの既定に任せる)"
        )
    )
    parser.add_argument(
        "--task",
        type=str,
        default=None,
        choices=list(TASKS),
        help=(
            "svg: 編集できるレイヤー付き SVG とプレビュー PNG を生成する。"
            "upscale: --reference の画像を拡大する（プロンプトは指定しない）。nb3 のみ対応"
        )
    )
    parser.add_argument(
        "--mask",
        type=str,
        default=None,
        help=(
            "マスク画像（PNG）。白い部分だけを編集する。1枚目の --reference が編集対象で、"
            "マスクはそれと同じ寸法にする。nb3 のみ対応"
        )
    )
    parser.add_argument(
        "--aspect",
        type=str,
        default=None,
        help=(
            f"アスペクト比 (デフォルト: --reference があれば送らずに参照画像の比率に任せ、"
            f"なければ {DEFAULT_ASPECT_RATIO}。--task upscale では指定不可)"
        )
    )
    parser.add_argument(
        "--output",
        type=str,
        default=DEFAULT_OUTPUT_DIR,
        help=f"出力ディレクトリ (デフォルト: {DEFAULT_OUTPUT_DIR})"
    )
    parser.add_argument(
        "--reference",
        type=str,
        action="append",
        default=[],
        help=f"参照画像のパス（複数指定可能。--mask と合わせて最大{MAX_INPUT_IMAGES}枚）"
    )
    return parser.parse_args(args)


def reserve_output_paths(output_dir: str, mime_types: list[str]) -> list[Path]:
    """出力ファイルのパスを決め、空ファイルを作って確保する

    1枚なら {timestamp}{ext}、2枚以上なら {timestamp}_00{ext}、{timestamp}_01{ext} ... とする。
    どれか1つでも既存のファイルと衝突したら、組全体を {timestamp}_1 ... の名前に変えて
    やり直す。排他的に作成するため、同じ秒の再実行や並行実行でも既存ファイルを上書きしない
    """
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    exts = [MIME_TO_EXT.get(mime_type, ".png") for mime_type in mime_types]
    counter = 0
    while True:
        stem = timestamp if counter == 0 else f"{timestamp}_{counter}"
        if len(exts) == 1:
            paths = [output_path / f"{stem}{exts[0]}"]
        else:
            paths = [output_path / f"{stem}_{i:02d}{ext}" for i, ext in enumerate(exts)]

        created: list[Path] = []
        try:
            for path in paths:
                path.open("xb").close()
                created.append(path)
            return paths
        except FileExistsError:
            for path in created:
                path.unlink()
            counter += 1
        except Exception:
            # 権限エラーなど衝突以外の失敗は、確保した分を消してから上げる
            for path in created:
                path.unlink(missing_ok=True)
            raise


def generate_image(
    prompt: str | None,
    resolution: str | None = None,
    aspect_ratio: str | None = None,
    output_dir: str = DEFAULT_OUTPUT_DIR,
    reference_images: list[str] | None = None,
    model: str = DEFAULT_MODEL,
    thinking: str | None = None,
    background: str | None = None,
    task: str | None = None,
    mask: str | None = None,
) -> list[str]:
    """
    Nano Banana (Gemini Image) APIで画像を生成する

    Args:
        prompt: 画像生成のプロンプト。task が upscale のときは None
        resolution: 出力解像度 (1K, 2K, 4K, 8K)。None ならモデル別デフォルト
            （task 指定時は送らずに API の既定に任せる）
        aspect_ratio: アスペクト比 (例: 1:1, 16:9)。None なら参照画像があれば送らず、
            なければ既定の 16:9
        output_dir: 出力ディレクトリ
        reference_images: 参照画像のパスリスト（mask と合わせて最大14枚）
        model: モデルエイリアス (nb3/lite/pro) またはモデルID。既定は nb3
        thinking: 思考の深さ (minimal/medium/high)。None なら送らずモデルの既定に任せる
        background: 背景 (auto/transparent/opaque)。None なら送らない。nb3 のみ
        task: svg（レイヤー付き SVG）/ upscale（参照画像の拡大）。nb3 のみ
        mask: マスク画像（PNG）のパス。1枚目の参照画像を編集対象とする。nb3 のみ

    Returns:
        保存した画像のファイルパスの一覧（応答の出力順）。失敗時は空リスト

    Raises:
        ImageSaveError: 画像の書き込みに失敗した。書き込めた画像はメタデータとギャラリーの
            処理まで済ませてあり、そのパスは saved_paths にある
    """
    model_id = resolve_model(model)

    # 解像度の解決（--task 指定時は送らずに API の既定に任せる）
    if resolution is None and task is None:
        resolution = MODEL_DEFAULT_RESOLUTION.get(model_id, FALLBACK_RESOLUTION)

    # モデル別の対応と、入力の組み合わせの検証
    error = (
        validate_resolution(model_id, resolution)
        or validate_thinking(model_id, thinking)
        or validate_feature(model_id, "background", background)
        or validate_feature(model_id, "task", task)
        or validate_feature(model_id, "mask", mask)
        or validate_inputs(prompt, task, mask, reference_images, aspect_ratio, thinking)
    )
    if error:
        print(f"[Error] {error}")
        return []

    # 参照画像の存在確認
    if reference_images:
        for image_path in reference_images:
            if not Path(image_path).exists():
                print(f"[Error] 参照画像が見つかりません: {image_path}")
                return []

    # マスクの形式と寸法の確認
    if mask is not None:
        error = validate_mask(mask, reference_images[0])
        if error:
            print(f"[Error] {error}")
            return []

    # 縦横比の解決（参照画像があれば送らずに参照画像の比率に任せる）
    if aspect_ratio is None and not reference_images:
        aspect_ratio = DEFAULT_ASPECT_RATIO

    client = genai.Client(
        http_options=types.HttpOptions(
            api_version=API_VERSION, timeout=REQUEST_TIMEOUT_MS
        )
    )

    # コンテンツの構築
    if task == "upscale":
        # 拡大は画像だけを送る（テキストを含めると HTTP 400）
        contents: list | str = [Image.open(path) for path in reference_images]
    elif mask is not None:
        # マスク編集: 編集対象（BASE_IMAGE）→ マスク（MASK）→ 残りの参照画像 → プロンプト
        base_path, *other_paths = reference_images
        contents = [
            image_part_with_role(base_path, types.ImageReferenceType.BASE_IMAGE),
            image_part_with_role(mask, types.ImageReferenceType.MASK),
            *[Image.open(path) for path in other_paths],
            prompt,
        ]
    elif reference_images:
        # 参照画像がある場合はリストで渡す
        contents = [Image.open(path) for path in reference_images]
        contents.append(prompt)
    else:
        # 参照画像がない場合はプロンプトのみ
        contents = prompt

    response = client.models.generate_content(
        model=model_id,
        contents=contents,
        config=types.GenerateContentConfig(
            response_modalities=["TEXT", "IMAGE"],
            # 出力 MIME は指定しない（透過なら PNG、不透明なら JPEG が返る仕様）
            image_config=types.ImageConfig(
                aspect_ratio=aspect_ratio,
                image_size=resolution,
                background=(
                    types.Background[background.upper()]
                    if background is not None
                    else None
                ),
                task=TASKS[task] if task is not None else None,
            ),
            thinking_config=(
                types.ThinkingConfig(
                    thinking_level=types.ThinkingLevel[thinking.upper()]
                )
                if thinking is not None
                else None
            ),
        )
    )

    # 応答が空（ブロックされた場合など）なら理由を表示して終える
    parts = response.parts
    if not parts:
        print(f"[Error] 応答に内容がありませんでした{describe_block_reason(response)}")
        return []

    # レスポンスから保存する画像を出力順に集める
    images = []
    for part in parts:
        if part.thought:
            # 思考途中のパート（下書き画像など）は保存しない
            continue
        if part.text is not None:
            print(f"[Info] {part.text}")
        elif part.inline_data is not None:
            blob = part.inline_data
            mime_type = normalize_mime(blob.mime_type)
            # as_image() はデータが空か、MIME がない・image/ で始まらないと None を返す
            image = part.as_image()
            if image is None:
                if not blob.data:
                    print(f"[Warning] データのない画像パートを読み飛ばしました（MIME: {blob.mime_type}）")
                    continue
                if mime_type is None:
                    print("[Warning] MIME タイプのない画像パートを image/png とみなして保存します")
                    mime_type = "image/png"
                elif not mime_type.startswith("image/"):
                    print(f"[Warning] 画像でないパートを読み飛ばしました（MIME: {blob.mime_type}）")
                    continue
                image = types.Image(image_bytes=blob.data, mime_type=mime_type)
            images.append((mime_type, image))

    if not images:
        print("[Warning] レスポンスに画像が含まれていませんでした")
        return []

    # APIが返す画像の実際のMIMEタイプを検出
    mime_types = [mime_type for mime_type, _ in images]
    if task == "svg" and "image/svg+xml" not in mime_types:
        print("[Info] SVG は返りませんでした。返ってきた画像だけを保存します")
    output_paths = reserve_output_paths(output_dir, mime_types)

    # 先に全画像を書き込む（後続のメタデータ・ギャラリーの処理が失敗しても画像本体は残すため）。
    # SDK の Image.save() は受け取ったバイト列をそのまま書き込む（PIL で再エンコードしない）
    # ため、透過 PNG のアルファチャンネルや SVG もそのまま保たれる。
    # 書き込みに失敗したら、そこから後ろの確保済みファイル（失敗したものを含む）を消し、
    # 書き込めた分だけ以降の処理を行ってから失敗を伝える
    written = 0
    save_error: tuple[Path, Exception] | None = None
    for (_, image), output_path in zip(images, output_paths):
        try:
            image.save(str(output_path))
        except Exception as e:
            save_error = (output_path, e)
            break
        written += 1
    if save_error is not None:
        for path in output_paths[written:]:
            path.unlink(missing_ok=True)

    # 拡大は入力1枚につき1枚が入力順に返る仕様。枚数が一致するときだけ元画像を記録する
    source_images = None
    if task == "upscale":
        if len(images) == len(reference_images):
            source_images = reference_images
        else:
            print(
                f"[Warning] 拡大の出力が {len(images)} 枚で、入力の {len(reference_images)} 枚と"
                "一致しません。元画像との対応（source_image）は記録しません"
            )

    # 生成条件（同じ生成の画像は同じ時刻・同じ group_id）
    base_metadata = build_metadata(
        prompt=prompt,
        model=model,
        model_id=model_id,
        resolution=resolution,
        aspect_ratio=aspect_ratio,
        reference_images=reference_images,
        mime_type=mime_types[0],
        thinking_level=thinking,
        background=background,
        task=task,
        mask=mask,
    )
    part_count = len(images)
    group_id = uuid.uuid4().hex if part_count > 1 else None

    saved_paths = []
    for index, (output_path, mime_type) in enumerate(
        zip(output_paths[:written], mime_types)
    ):
        metadata = {**base_metadata, "mime_type": mime_type}
        if group_id is not None:
            metadata.update(
                group_id=group_id, part_index=index, part_count=part_count
            )
        if source_images is not None:
            metadata["source_image"] = source_images[index]
        sidecar_path = save_metadata(output_path, metadata)

        # ギャラリーストアへ蓄積（失敗しても生成自体は成功扱い。残りの画像の蓄積は続ける）
        try:
            stored_path = store_in_gallery(output_path, metadata)
            print(f"[Info] ギャラリーへ蓄積しました: {stored_path}")
        except Exception as e:
            print(f"[Warning] ギャラリーへの蓄積に失敗しました: {e}")

        print(f"[Success] 画像を保存しました: {output_path}")
        print(f"[Info] メタデータを保存しました: {sidecar_path}")
        saved_paths.append(str(output_path))

    if save_error is not None:
        failed_path, cause = save_error
        raise ImageSaveError(
            f"画像の書き込みに失敗しました（{failed_path}）: {cause}", saved_paths
        ) from cause
    return saved_paths


def main():
    """メイン関数"""
    args = parse_args()

    try:
        result = generate_image(
            prompt=args.prompt,
            resolution=args.resolution,
            aspect_ratio=args.aspect,
            output_dir=args.output,
            reference_images=args.reference if args.reference else None,
            model=args.model,
            thinking=args.thinking,
            background=args.background,
            task=args.task,
            mask=args.mask,
        )
        if not result:
            sys.exit(1)
    except ImageSaveError as e:
        # 書き込めた画像は [Success] で表示済み
        print(f"[Error] {e}")
        sys.exit(1)
    except Exception as e:
        print(f"[Error] 画像生成に失敗しました: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
