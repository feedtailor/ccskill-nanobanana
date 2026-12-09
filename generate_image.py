#!/usr/bin/env python3
"""
ccskill-nanobanana 画像生成スクリプト

Google Nano Banana シリーズ（Gemini Image API）を使用して画像を生成します。
- Nano Banana 2 Lite (gemini-3.1-flash-lite-image): 低コスト・高速（デフォルト）
- Nano Banana Pro (gemini-3-pro-image): 高品質・高解像度（最大 4K）
- Nano Banana 3 (gemini-nano-banana-3): 最大 8K。思考の深さを minimal / medium / high から選べる。透過背景に対応

使用方法:
    python generate_image.py "プロンプト" [--model lite|pro|nb3] [--resolution 1K] [--aspect 1:1]
    python generate_image.py "プロンプト" --model nb3 --resolution 8K --thinking high
    python generate_image.py "ロゴ" --model nb3 --background transparent
    python generate_image.py "背景を変更" --reference original.png

環境変数:
    GEMINI_API_KEY: Google AI Studio で取得したAPIキー
    （.env ファイルに記載可能）
"""

import argparse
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
from PIL import Image

# このスクリプトと同じディレクトリの .env を読み込む
_script_dir = Path(__file__).parent
load_dotenv(_script_dir / ".env")

# デフォルト値
DEFAULT_MODEL = "lite"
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
    "gemini-nano-banana-3": frozenset({"background"}),
}

# 機能名とエラーメッセージに出すオプション名の対応
FEATURE_OPTIONS = {
    "background": "--background",
}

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
}

# ギャラリーストア（全プロジェクト横断の生成画像蓄積先）
GALLERY_DIR_ENV = "CCSKILL_NANOBANANA_GALLERY_DIR"
DEFAULT_GALLERY_DIR = Path.home() / ".ccskill-nanobanana" / "gallery"


def resolve_model(model: str) -> str:
    """モデルエイリアス（lite/pro）をモデルIDに解決する。エイリアス以外はそのまま返す"""
    return MODEL_ALIASES.get(model, model)


def validate_resolution(model_id: str, resolution: str) -> str | None:
    """モデルと解像度の組み合わせを検証する。問題なければNone、問題があればエラーメッセージを返す"""
    supported = MODEL_RESOLUTIONS.get(model_id)
    if supported is None:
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
    prompt: str,
    model: str,
    model_id: str,
    resolution: str,
    aspect_ratio: str,
    reference_images: list[str] | None,
    mime_type: str,
    thinking_level: str | None = None,
    background: str | None = None,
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
        help="画像生成のプロンプト"
    )
    parser.add_argument(
        "--model",
        type=str,
        default=DEFAULT_MODEL,
        help=(
            f"使用モデル: lite (Nano Banana 2 Lite) / pro (Nano Banana Pro) "
            f"/ nb3 (Nano Banana 3) / 任意のモデルID (デフォルト: {DEFAULT_MODEL})"
        )
    )
    parser.add_argument(
        "--resolution",
        type=str,
        default=None,
        choices=["1K", "2K", "4K", "8K"],
        help=(
            "出力解像度。lite は 1K のみ、pro は 4K まで、nb3 は 8K まで "
            "(デフォルト: lite=1K, pro=2K, nb3=1K)"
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
        "--aspect",
        type=str,
        default=DEFAULT_ASPECT_RATIO,
        help=f"アスペクト比 (デフォルト: {DEFAULT_ASPECT_RATIO})"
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
        help="参照画像のパス（複数指定可能、最大14枚）"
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


def generate_image(
    prompt: str,
    resolution: str | None = None,
    aspect_ratio: str = DEFAULT_ASPECT_RATIO,
    output_dir: str = DEFAULT_OUTPUT_DIR,
    reference_images: list[str] | None = None,
    model: str = DEFAULT_MODEL,
    thinking: str | None = None,
    background: str | None = None,
) -> list[str]:
    """
    Nano Banana (Gemini Image) APIで画像を生成する

    Args:
        prompt: 画像生成のプロンプト
        resolution: 出力解像度 (1K, 2K, 4K, 8K)。None ならモデル別デフォルト
        aspect_ratio: アスペクト比 (例: 1:1, 16:9)
        output_dir: 出力ディレクトリ
        reference_images: 参照画像のパスリスト（最大14枚）
        model: モデルエイリアス (lite/pro/nb3) またはモデルID
        thinking: 思考の深さ (minimal/medium/high)。None なら送らずモデルの既定に任せる
        background: 背景 (auto/transparent/opaque)。None なら送らない。nb3 のみ

    Returns:
        保存した画像のファイルパスの一覧（応答の出力順）。失敗時は空リスト
    """
    model_id = resolve_model(model)

    # 解像度の解決とモデル別バリデーション
    if resolution is None:
        resolution = MODEL_DEFAULT_RESOLUTION.get(model_id, FALLBACK_RESOLUTION)
    error = (
        validate_resolution(model_id, resolution)
        or validate_thinking(model_id, thinking)
        or validate_feature(model_id, "background", background)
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

    client = genai.Client(
        http_options=types.HttpOptions(
            api_version=API_VERSION, timeout=REQUEST_TIMEOUT_MS
        )
    )

    # コンテンツの構築
    if reference_images:
        # 参照画像がある場合はリストで渡す
        contents: list = []
        for image_path in reference_images:
            img = Image.open(image_path)
            contents.append(img)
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

    # レスポンスから保存する画像パートを出力順に集める
    image_parts = []
    for part in response.parts:
        if part.thought:
            # 思考途中のパート（下書き画像など）は保存しない
            continue
        if part.text is not None:
            print(f"[Info] {part.text}")
        elif part.inline_data is not None:
            image_parts.append(part)

    if not image_parts:
        print("[Warning] レスポンスに画像が含まれていませんでした")
        return []

    # APIが返す画像の実際のMIMEタイプを検出
    mime_types = [part.inline_data.mime_type or "image/png" for part in image_parts]
    output_paths = reserve_output_paths(output_dir, mime_types)

    # 先に全画像を書き込む（後続のメタデータ・ギャラリーの処理が失敗しても画像本体は残すため）。
    # SDK の Image.save() は受け取ったバイト列をそのまま書き込む（PIL で再エンコードしない）
    # ため、透過 PNG のアルファチャンネルも保たれる
    for part, output_path in zip(image_parts, output_paths):
        part.as_image().save(str(output_path))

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
    )
    part_count = len(image_parts)
    group_id = uuid.uuid4().hex if part_count > 1 else None

    saved_paths = []
    for index, (output_path, mime_type) in enumerate(zip(output_paths, mime_types)):
        metadata = {**base_metadata, "mime_type": mime_type}
        if group_id is not None:
            metadata.update(
                group_id=group_id, part_index=index, part_count=part_count
            )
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

    return saved_paths


def main():
    """メイン関数"""
    args = parse_args()

    # 参照画像の数をチェック
    if args.reference and len(args.reference) > 14:
        print("[Error] 参照画像は最大14枚までです")
        sys.exit(1)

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
        )
        if not result:
            sys.exit(1)
    except Exception as e:
        print(f"[Error] 画像生成に失敗しました: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
