#!/usr/bin/env python3
"""
ccskill-nanobanana 画像生成スクリプト

Google Nano Banana シリーズ（Gemini Image API）または Atlas Cloud を使用して画像を生成します。
- Nano Banana 2 Lite (gemini-3.1-flash-lite-image): 低コスト・高速（デフォルト）
- Nano Banana Pro (gemini-3-pro-image): 高品質・高解像度

使用方法:
    python generate_image.py "プロンプト" [--provider gemini|atlas] [--model MODEL]
    python generate_image.py "背景を変更" --reference original.png

環境変数:
    GEMINI_API_KEY: Google AI Studio で取得したAPIキー
    ATLASCLOUD_API_KEY: Atlas Cloud で取得したAPIキー
    （.env ファイルに記載可能）
"""

import argparse
import json
import mimetypes
import os
import shutil
import sys
import time
from datetime import datetime
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from dotenv import load_dotenv
from google import genai
from google.genai import types
from PIL import Image

# このスクリプトと同じディレクトリの .env を読み込む
_script_dir = Path(__file__).parent
load_dotenv(_script_dir / ".env")

# デフォルト値
DEFAULT_PROVIDER = "gemini"
DEFAULT_MODEL = "lite"
DEFAULT_ASPECT_RATIO = "16:9"
DEFAULT_OUTPUT_DIR = "./generated_images"

ATLAS_API_BASE = "https://api.atlascloud.ai"
ATLAS_DEFAULT_MODEL = "black-forest-labs/flux-schnell"
ATLAS_USER_AGENT = "ccskill-nanobanana/1.0"
ATLAS_POLL_INTERVAL_SECONDS = 2
ATLAS_POLL_MAX_ATTEMPTS = 90
ATLAS_GET_RETRY_LIMIT = 3
ATLAS_ASPECT_SIZES = {
    "1:1": "1024*1024",
    "16:9": "1344*768",
    "9:16": "768*1344",
    "4:3": "1152*896",
    "3:2": "1216*832",
    "2:3": "832*1216",
}

# モデルエイリアスからモデルIDへのマッピング
MODEL_ALIASES = {
    "lite": "gemini-3.1-flash-lite-image",  # Nano Banana 2 Lite
    "pro": "gemini-3-pro-image",  # Nano Banana Pro
}

# モデルIDごとの対応解像度（未掲載のモデルIDはバリデーションしない）
MODEL_RESOLUTIONS = {
    "gemini-3.1-flash-lite-image": ["1K"],
    "gemini-3-pro-image": ["1K", "2K", "4K"],
}

# モデルIDごとのデフォルト解像度
MODEL_DEFAULT_RESOLUTION = {
    "gemini-3.1-flash-lite-image": "1K",
    "gemini-3-pro-image": "2K",
}
FALLBACK_RESOLUTION = "1K"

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
    provider: str = DEFAULT_PROVIDER,
) -> dict:
    """生成条件を記録するメタデータを構築する"""
    return {
        "provider": provider,
        "model": model_id,
        "model_alias": model,
        "prompt": prompt,
        "resolution": resolution,
        "aspect_ratio": aspect_ratio,
        "reference_images": list(reference_images) if reference_images else [],
        "mime_type": mime_type,
        "timestamp": datetime.now().isoformat(timespec="seconds"),
    }


def save_metadata(image_path: Path, metadata: dict) -> Path:
    """画像と同じフォルダに {画像名}.json としてメタデータを保存する"""
    sidecar_path = Path(str(image_path) + ".json")
    sidecar_path.write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return sidecar_path


def finalize_image(
    image_path: Path,
    prompt: str,
    model: str,
    model_id: str,
    resolution: str,
    aspect_ratio: str,
    reference_images: list[str] | None,
    mime_type: str,
    provider: str,
) -> str:
    """メタデータ保存とギャラリー登録を共通化する"""
    metadata = build_metadata(
        prompt=prompt,
        model=model,
        model_id=model_id,
        resolution=resolution,
        aspect_ratio=aspect_ratio,
        reference_images=reference_images,
        mime_type=mime_type,
        provider=provider,
    )
    sidecar_path = save_metadata(image_path, metadata)

    try:
        stored_path = store_in_gallery(image_path, metadata)
        print(f"[Info] ギャラリーへ蓄積しました: {stored_path}")
    except Exception as e:
        print(f"[Warning] ギャラリーへの蓄積に失敗しました: {e}")

    print(f"[Success] 画像を保存しました: {image_path}")
    print(f"[Info] メタデータを保存しました: {sidecar_path}")
    return str(image_path)


def atlas_api_key() -> str | None:
    """Atlas Cloud APIキーを互換環境変数から取得する"""
    return os.environ.get("ATLASCLOUD_API_KEY") or os.environ.get(
        "ATLAS_CLOUD_API_KEY"
    )


def atlas_json_request(
    url: str,
    api_key: str,
    method: str = "GET",
    payload: dict | None = None,
) -> dict:
    """Atlas CloudへJSONリクエストを1回送る。呼び出し側がGETだけ再試行する"""
    body = None
    headers = {
        "Accept": "application/json",
        "Authorization": f"Bearer {api_key}",
        "User-Agent": ATLAS_USER_AGENT,
    }
    if payload is not None:
        body = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    request = Request(url, data=body, headers=headers, method=method)
    with urlopen(request, timeout=60) as response:
        result = json.loads(response.read().decode("utf-8"))
    if not isinstance(result, dict):
        raise RuntimeError("Atlas Cloud returned a non-object JSON response")
    return result


def atlas_prediction(payload: dict) -> dict:
    """ラップ済み・未ラップのAtlasレスポンスをPredictionへ正規化する"""
    prediction = payload.get("data", payload)
    if not isinstance(prediction, dict):
        raise RuntimeError("Atlas Cloud response does not contain prediction data")
    return prediction


def poll_atlas_prediction(
    result_url: str,
    api_key: str,
    initial_prediction: dict,
) -> dict:
    """生成結果を有界ポーリングする。ネットワーク再試行はGETだけに限定する"""
    prediction = initial_prediction
    get_failures = 0

    for _ in range(ATLAS_POLL_MAX_ATTEMPTS):
        status = str(prediction.get("status", "")).lower()
        if status in {"succeeded", "completed"}:
            return prediction
        if status in {"failed", "canceled", "cancelled"}:
            detail = prediction.get("logs") or prediction.get("error") or status
            raise RuntimeError(f"Atlas Cloud generation failed: {detail}")

        if prediction is not initial_prediction:
            time.sleep(ATLAS_POLL_INTERVAL_SECONDS)

        try:
            prediction = atlas_prediction(atlas_json_request(result_url, api_key))
            get_failures = 0
        except (HTTPError, URLError, TimeoutError) as error:
            get_failures += 1
            if get_failures >= ATLAS_GET_RETRY_LIMIT:
                raise RuntimeError(
                    "Atlas Cloud result polling failed after bounded GET retries"
                ) from error
            time.sleep(2 ** (get_failures - 1))

    raise TimeoutError("Atlas Cloud generation timed out")


def download_atlas_image(url: str, output_dir: str) -> tuple[Path, str]:
    """Atlas出力URLを1回取得して保存する"""
    request = Request(
        url,
        headers={"Accept": "image/*", "User-Agent": ATLAS_USER_AGENT},
    )
    with urlopen(request, timeout=60) as response:
        image_bytes = response.read()
        content_type = (response.headers.get("Content-Type") or "").split(";", 1)[0]
    if not image_bytes:
        raise RuntimeError("Atlas Cloud returned an empty image")

    guessed_type = mimetypes.guess_type(url.split("?", 1)[0])[0]
    mime_type = content_type if content_type.startswith("image/") else guessed_type
    if not mime_type or not mime_type.startswith("image/"):
        mime_type = "image/png"
    output_path = get_output_path(output_dir, mime_type)
    output_path.write_bytes(image_bytes)
    return output_path, mime_type


def generate_atlas_image(
    prompt: str,
    resolution: str | None,
    aspect_ratio: str,
    output_dir: str,
    reference_images: list[str] | None,
    model: str,
) -> str | None:
    """Atlas Cloudの非同期Image APIで文生図を実行する"""
    if reference_images:
        print("[Error] Atlas provider currently supports text-to-image only")
        return None
    if resolution not in {None, "1K"}:
        print("[Error] Atlas provider currently supports 1K output only")
        return None
    size = ATLAS_ASPECT_SIZES.get(aspect_ratio)
    if size is None:
        supported = ", ".join(ATLAS_ASPECT_SIZES)
        print(f"[Error] Atlas provider aspect ratio must be one of: {supported}")
        return None

    api_key = atlas_api_key()
    if not api_key:
        print("[Error] ATLASCLOUD_API_KEY is not configured")
        return None

    model_id = ATLAS_DEFAULT_MODEL if model == DEFAULT_MODEL else model
    if model_id != ATLAS_DEFAULT_MODEL:
        print(f"[Error] Atlas provider currently supports {ATLAS_DEFAULT_MODEL} only")
        return None
    submit_url = f"{ATLAS_API_BASE}/api/v1/model/generateImage"
    submitted = atlas_prediction(
        atlas_json_request(
            submit_url,
            api_key,
            method="POST",
            payload={
                "model": model_id,
                "prompt": prompt,
                "size": size,
                "num_images": 1,
            },
        )
    )
    prediction_id = submitted.get("id")
    if not prediction_id:
        raise RuntimeError("Atlas Cloud submission did not return a prediction ID")
    result_url = f"{ATLAS_API_BASE}/api/v1/model/result/{prediction_id}"

    prediction = poll_atlas_prediction(result_url, api_key, submitted)
    outputs = prediction.get("output") or prediction.get("outputs") or []
    if isinstance(outputs, str):
        outputs = [outputs]
    if not outputs:
        raise RuntimeError("Atlas Cloud succeeded without an output URL")

    output_path, mime_type = download_atlas_image(outputs[0], output_dir)
    return finalize_image(
        image_path=output_path,
        prompt=prompt,
        model=model_id,
        model_id=model_id,
        resolution="1K",
        aspect_ratio=aspect_ratio,
        reference_images=None,
        mime_type=mime_type,
        provider="atlas",
    )


def parse_args(args: list[str] | None = None) -> argparse.Namespace:
    """コマンドライン引数をパースする"""
    parser = argparse.ArgumentParser(
        description="Gemini ImageまたはAtlas Cloud APIで画像を生成します"
    )
    parser.add_argument(
        "prompt",
        type=str,
        help="画像生成のプロンプト"
    )
    parser.add_argument(
        "--provider",
        choices=["gemini", "atlas"],
        default=DEFAULT_PROVIDER,
        help=f"画像生成プロバイダー (デフォルト: {DEFAULT_PROVIDER})",
    )
    parser.add_argument(
        "--model",
        type=str,
        default=DEFAULT_MODEL,
        help=(
            f"使用モデル: lite (Nano Banana 2 Lite) / pro (Nano Banana Pro) "
            f"/ プロバイダー固有のモデルID (デフォルト: {DEFAULT_MODEL})"
        )
    )
    parser.add_argument(
        "--resolution",
        type=str,
        default=None,
        choices=["1K", "2K", "4K"],
        help="出力解像度 (デフォルト: lite=1K, pro=2K)"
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


def get_output_path(output_dir: str, mime_type: str = "image/png") -> Path:
    """出力ファイルパスを生成する"""
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    # タイムスタンプ形式のファイル名
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    ext = MIME_TO_EXT.get(mime_type, ".png")
    return output_path / f"{timestamp}{ext}"


def generate_image(
    prompt: str,
    resolution: str | None = None,
    aspect_ratio: str = DEFAULT_ASPECT_RATIO,
    output_dir: str = DEFAULT_OUTPUT_DIR,
    reference_images: list[str] | None = None,
    model: str = DEFAULT_MODEL,
    provider: str = DEFAULT_PROVIDER,
) -> str | None:
    """
    Gemini ImageまたはAtlas Cloud APIで画像を生成する

    Args:
        prompt: 画像生成のプロンプト
        resolution: 出力解像度 (1K, 2K, 4K)。None ならモデル別デフォルト
        aspect_ratio: アスペクト比 (例: 1:1, 16:9)
        output_dir: 出力ディレクトリ
        reference_images: 参照画像のパスリスト（最大14枚）
        model: モデルエイリアス (lite/pro) またはモデルID
        provider: gemini または atlas

    Returns:
        生成された画像のファイルパス、失敗時はNone
    """
    if provider == "atlas":
        return generate_atlas_image(
            prompt=prompt,
            resolution=resolution,
            aspect_ratio=aspect_ratio,
            output_dir=output_dir,
            reference_images=reference_images,
            model=model,
        )
    if provider != "gemini":
        print(f"[Error] 未対応のプロバイダーです: {provider}")
        return None

    model_id = resolve_model(model)

    # 解像度の解決とモデル別バリデーション
    if resolution is None:
        resolution = MODEL_DEFAULT_RESOLUTION.get(model_id, FALLBACK_RESOLUTION)
    error = validate_resolution(model_id, resolution)
    if error:
        print(f"[Error] {error}")
        return None

    # 参照画像の存在確認
    if reference_images:
        for image_path in reference_images:
            if not Path(image_path).exists():
                print(f"[Error] 参照画像が見つかりません: {image_path}")
                return None

    client = genai.Client()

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
            image_config=types.ImageConfig(
                aspect_ratio=aspect_ratio,
                image_size=resolution
            )
        )
    )

    # レスポンスから画像を取得して保存
    for part in response.parts:
        if part.text is not None:
            print(f"[Info] {part.text}")
        elif part.inline_data is not None:
            # APIが返す画像の実際のMIMEタイプを検出
            mime_type = part.inline_data.mime_type or "image/png"
            image = part.as_image()
            output_path = get_output_path(output_dir, mime_type)
            image.save(str(output_path))

            return finalize_image(
                image_path=output_path,
                prompt=prompt,
                model=model,
                model_id=model_id,
                resolution=resolution,
                aspect_ratio=aspect_ratio,
                reference_images=reference_images,
                mime_type=mime_type,
                provider="gemini",
            )

    print("[Warning] レスポンスに画像が含まれていませんでした")
    return None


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
            provider=args.provider,
        )
        if result is None:
            sys.exit(1)
    except Exception as e:
        print(f"[Error] 画像生成に失敗しました: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
