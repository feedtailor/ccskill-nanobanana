"""
Nano Banana Pro 画像生成スクリプトのテスト
"""

import json
import os
import sys
import tempfile
from datetime import datetime
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

import io

import pytest
from PIL import Image as PILImage
from PIL import ImageOps as PILImageOps
from google.genai import types

# テスト対象モジュールのパスを追加
sys.path.insert(0, str(Path(__file__).parent.parent))

import generate_image as gi_module
from generate_image import (
    generate_image,
    parse_args,
    reserve_output_paths,
    main,
    get_gallery_dir,
    load_index,
    store_in_gallery,
    resolve_model,
    validate_resolution,
    validate_thinking,
    validate_feature,
    DEFAULT_MODEL,
    DEFAULT_ASPECT_RATIO,
    DEFAULT_OUTPUT_DIR,
    GALLERY_DIR_ENV,
    MIME_TO_EXT,
    MODEL_ALIASES,
    MODEL_RESOLUTIONS,
    MODEL_DEFAULT_RESOLUTION,
)


@pytest.fixture(autouse=True)
def _forbid_real_api(monkeypatch):
    """genai をモックし忘れたテストが実際の API を呼ばないよう、SDK の送信処理を止める"""
    from google.genai import _api_client

    def _forbidden(*args, **kwargs):
        raise RuntimeError("テストから実際の API を呼ぼうとしました")

    monkeypatch.setattr(_api_client.BaseApiClient, "request", _forbidden)
    monkeypatch.setattr(_api_client.BaseApiClient, "request_streamed", _forbidden)


@pytest.fixture(autouse=True)
def _isolate_gallery(tmp_path, monkeypatch):
    """テストが実ユーザのギャラリーストアに触れないよう隔離する"""
    monkeypatch.setenv(GALLERY_DIR_ENV, str(tmp_path / "gallery"))


class TestParseArgs:
    """コマンドライン引数パーサーのテスト"""

    def test_prompt_only(self):
        """プロンプトのみ指定"""
        args = parse_args(["猫がピアノを弾いている"])
        assert args.prompt == "猫がピアノを弾いている"
        assert args.resolution is None  # モデル別デフォルトに解決される
        assert args.aspect is None  # 参照画像の有無で generate_image が解決する
        assert args.output == DEFAULT_OUTPUT_DIR
        assert args.model == DEFAULT_MODEL

    def test_with_resolution(self):
        """解像度を指定"""
        args = parse_args(["プロンプト", "--resolution", "4K"])
        assert args.resolution == "4K"

    def test_with_aspect_ratio(self):
        """アスペクト比を指定"""
        args = parse_args(["プロンプト", "--aspect", "16:9"])
        assert args.aspect == "16:9"

    def test_with_output_dir(self):
        """出力ディレクトリを指定"""
        args = parse_args(["プロンプト", "--output", "./custom_output/"])
        assert args.output == "./custom_output/"

    def test_all_options(self):
        """全オプションを指定"""
        args = parse_args([
            "風景画",
            "--resolution", "1K",
            "--aspect", "4:3",
            "--output", "/tmp/images/"
        ])
        assert args.prompt == "風景画"
        assert args.resolution == "1K"
        assert args.aspect == "4:3"
        assert args.output == "/tmp/images/"


class TestGetOutputPath:
    """出力パス生成のテスト"""

    def test_creates_directory_if_not_exists(self):
        """ディレクトリが存在しない場合は作成される"""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = Path(tmpdir) / "new_dir"
            [output_path] = reserve_output_paths(str(output_dir), ["image/png"])
            assert output_dir.exists()
            assert output_path.parent == output_dir

    def test_filename_format(self):
        """ファイル名がタイムスタンプ形式である"""
        with tempfile.TemporaryDirectory() as tmpdir:
            [output_path] = reserve_output_paths(tmpdir, ["image/png"])
            # ファイル名が YYYYMMDD_HHMMSS.png 形式であること
            filename = output_path.name
            assert filename.endswith(".png")
            # 数字とアンダースコアのみで構成
            name_without_ext = filename[:-4]
            assert name_without_ext.replace("_", "").isdigit()
            assert len(name_without_ext) == 15  # YYYYMMDD_HHMMSS


class TestGenerateImage:
    """画像生成のテスト"""

    @patch("generate_image.genai")
    def test_successful_generation(self, mock_genai):
        """正常に画像が生成される"""
        # モックの設定
        mock_client = Mock()
        mock_genai.Client.return_value = mock_client

        mock_image = Mock()
        mock_image.save = Mock()

        mock_inline_data = Mock()
        mock_inline_data.mime_type = "image/png"

        mock_part = Mock()
        mock_part.text = None
        mock_part.thought = None
        mock_part.inline_data = mock_inline_data
        mock_part.as_image.return_value = mock_image

        mock_response = Mock()
        mock_response.parts = [mock_part]
        mock_client.models.generate_content.return_value = mock_response

        with tempfile.TemporaryDirectory() as tmpdir:
            [result] = generate_image(
                prompt="テスト画像",
                resolution="1K",
                aspect_ratio="1:1",
                output_dir=tmpdir,
                model="lite",
            )

            # API呼び出しの確認
            mock_client.models.generate_content.assert_called_once()
            call_kwargs = mock_client.models.generate_content.call_args
            assert call_kwargs.kwargs["model"] == "gemini-3.1-flash-lite-image"

            # 画像保存の確認
            mock_image.save.assert_called_once()
            assert result is not None
            assert result.endswith(".png")

    @patch("generate_image.genai")
    def test_no_image_in_response(self, mock_genai):
        """レスポンスに画像がない場合はNoneを返す"""
        mock_client = Mock()
        mock_genai.Client.return_value = mock_client

        mock_part = Mock()
        mock_part.text = "テキストのみ"
        mock_part.thought = None
        mock_part.inline_data = None

        mock_response = Mock()
        mock_response.parts = [mock_part]
        mock_client.models.generate_content.return_value = mock_response

        with tempfile.TemporaryDirectory() as tmpdir:
            result = generate_image(
                prompt="テスト",
                resolution="1K",
                aspect_ratio="1:1",
                output_dir=tmpdir
            )
            assert result == []

    @patch("generate_image.genai")
    def test_api_error_handling(self, mock_genai):
        """APIエラー時に例外が発生する"""
        mock_client = Mock()
        mock_genai.Client.return_value = mock_client
        mock_client.models.generate_content.side_effect = Exception("API Error")

        with tempfile.TemporaryDirectory() as tmpdir:
            with pytest.raises(Exception, match="API Error"):
                generate_image(
                    prompt="テスト",
                    resolution="1K",
                    aspect_ratio="1:1",
                    output_dir=tmpdir
                )


class TestClientConfig:
    """SDK 3.x 対応のクライアント設定 (issue 035)"""

    def test_installed_sdk_is_3_8_or_later(self):
        """venv の google-genai が 3.8.0 以上(新機能の型が使える)"""
        import google.genai
        major, minor = (int(x) for x in google.genai.__version__.split(".")[:2])
        assert (major, minor) >= (3, 8)

    @patch("generate_image.genai")
    def test_client_uses_v1beta_and_long_timeout(self, mock_genai):
        """v1beta を明示し、8K・レイヤー分解用に 300 秒以上のタイムアウトを設定する"""
        mock_client = Mock()
        mock_genai.Client.return_value = mock_client
        mock_client.models.generate_content.return_value = types.GenerateContentResponse()

        with tempfile.TemporaryDirectory() as tmpdir:
            generate_image(prompt="テスト", output_dir=tmpdir)

        http_options = mock_genai.Client.call_args.kwargs["http_options"]
        assert http_options.api_version == "v1beta"
        assert http_options.timeout >= 300_000  # ミリ秒


class TestReferenceImageOption:
    """参照画像オプションのテスト"""

    def test_no_reference_image(self):
        """参照画像なしの場合は空リスト"""
        args = parse_args(["プロンプト"])
        assert args.reference == []

    def test_single_reference_image(self):
        """参照画像を1つ指定"""
        args = parse_args(["プロンプト", "--reference", "image.png"])
        assert args.reference == ["image.png"]

    def test_multiple_reference_images(self):
        """参照画像を複数指定"""
        args = parse_args([
            "プロンプト",
            "--reference", "image1.png",
            "--reference", "image2.png",
            "--reference", "image3.png"
        ])
        assert args.reference == ["image1.png", "image2.png", "image3.png"]

    @patch("generate_image.genai")
    @patch("generate_image.Image")
    def test_generate_with_reference_image(self, mock_pil_image, mock_genai):
        """参照画像付きで画像生成"""
        # モックの設定
        mock_client = Mock()
        mock_genai.Client.return_value = mock_client

        mock_loaded_image = Mock()
        mock_pil_image.open.return_value = mock_loaded_image

        mock_image = Mock()
        mock_image.save = Mock()

        mock_inline_data = Mock()
        mock_inline_data.mime_type = "image/jpeg"

        mock_part = Mock()
        mock_part.text = None
        mock_part.thought = None
        mock_part.inline_data = mock_inline_data
        mock_part.as_image.return_value = mock_image

        mock_response = Mock()
        mock_response.parts = [mock_part]
        mock_client.models.generate_content.return_value = mock_response

        with tempfile.TemporaryDirectory() as tmpdir:
            # ダミーの参照画像ファイルを作成
            ref_image_path = Path(tmpdir) / "reference.png"
            ref_image_path.touch()

            [result] = generate_image(
                prompt="背景を夕焼けに変更",
                resolution="1K",
                aspect_ratio="1:1",
                output_dir=tmpdir,
                reference_images=[str(ref_image_path)]
            )

            # 画像が読み込まれたことを確認
            mock_pil_image.open.assert_called_once_with(str(ref_image_path))

            # API呼び出しで画像が含まれていることを確認
            call_kwargs = mock_client.models.generate_content.call_args
            contents = call_kwargs.kwargs["contents"]
            assert mock_loaded_image in contents
            assert "背景を夕焼けに変更" in contents

            assert result is not None


class TestReferenceImageValidation:
    """参照画像の検証テスト"""

    def test_nonexistent_reference_image_returns_none(self):
        """存在しない参照画像を指定した場合はNoneを返す"""
        with tempfile.TemporaryDirectory() as tmpdir:
            result = generate_image(
                prompt="テスト",
                resolution="1K",
                aspect_ratio="1:1",
                output_dir=tmpdir,
                reference_images=["/nonexistent/path/to/image.png"]
            )
            assert result == []

    def test_nonexistent_reference_image_prints_error(self, capsys):
        """存在しない参照画像を指定した場合はエラーメッセージを出力"""
        with tempfile.TemporaryDirectory() as tmpdir:
            generate_image(
                prompt="テスト",
                resolution="1K",
                aspect_ratio="1:1",
                output_dir=tmpdir,
                reference_images=["/nonexistent/path/to/image.png"]
            )
            captured = capsys.readouterr()
            assert "[Error]" in captured.out
            assert "参照画像が見つかりません" in captured.out
            assert "/nonexistent/path/to/image.png" in captured.out


class TestDefaultValues:
    """デフォルト値のテスト"""

    def test_default_model_is_nb3(self):
        """デフォルトモデルは nb3 (Nano Banana 3)"""
        assert DEFAULT_MODEL == "nb3"

    def test_default_aspect_ratio(self):
        assert DEFAULT_ASPECT_RATIO == "16:9"

    def test_default_output_dir(self):
        assert DEFAULT_OUTPUT_DIR == "./generated_images"


class TestModelOption:
    """モデルオプションのテスト (issue 007)"""

    def test_model_aliases(self):
        """lite / pro / nb3 エイリアスが正しいモデルIDに対応"""
        assert MODEL_ALIASES["lite"] == "gemini-3.1-flash-lite-image"
        assert MODEL_ALIASES["pro"] == "gemini-3-pro-image"
        assert MODEL_ALIASES["nb3"] == "gemini-nano-banana-3"

    def test_resolve_model_lite(self):
        assert resolve_model("lite") == "gemini-3.1-flash-lite-image"

    def test_resolve_model_pro(self):
        assert resolve_model("pro") == "gemini-3-pro-image"

    def test_resolve_model_passthrough(self):
        """エイリアス以外のモデルIDはそのまま通す"""
        assert resolve_model("gemini-3.1-flash-image") == "gemini-3.1-flash-image"

    def test_parse_args_model_pro(self):
        args = parse_args(["プロンプト", "--model", "pro"])
        assert args.model == "pro"

    def test_parse_args_model_full_id(self):
        """任意のモデルID文字列も受け付ける"""
        args = parse_args(["プロンプト", "--model", "gemini-3.1-flash-image"])
        assert args.model == "gemini-3.1-flash-image"

    def test_lite_supports_1k_only(self):
        assert MODEL_RESOLUTIONS["gemini-3.1-flash-lite-image"] == ["1K"]

    def test_pro_supports_up_to_4k(self):
        assert MODEL_RESOLUTIONS["gemini-3-pro-image"] == ["1K", "2K", "4K"]

    def test_nb3_supports_up_to_8k(self):
        assert MODEL_RESOLUTIONS["gemini-nano-banana-3"] == ["1K", "2K", "4K", "8K"]

    def test_default_resolution_per_model(self):
        """モデル別デフォルト解像度: lite=1K, pro=2K, nb3=1K"""
        assert MODEL_DEFAULT_RESOLUTION["gemini-3.1-flash-lite-image"] == "1K"
        assert MODEL_DEFAULT_RESOLUTION["gemini-3-pro-image"] == "2K"
        assert MODEL_DEFAULT_RESOLUTION["gemini-nano-banana-3"] == "1K"


class TestValidateResolution:
    """モデル別解像度バリデーションのテスト (issue 007)"""

    def test_lite_1k_is_valid(self):
        assert validate_resolution("gemini-3.1-flash-lite-image", "1K") is None

    def test_lite_2k_is_invalid(self):
        error = validate_resolution("gemini-3.1-flash-lite-image", "2K")
        assert error is not None
        assert "1K" in error

    def test_lite_4k_is_invalid(self):
        assert validate_resolution("gemini-3.1-flash-lite-image", "4K") is not None

    def test_pro_4k_is_valid(self):
        assert validate_resolution("gemini-3-pro-image", "4K") is None

    def test_unknown_model_skips_validation(self):
        """未知のモデルIDはバリデーションをスキップ"""
        assert validate_resolution("some-future-model", "4K") is None

    def test_8k_only_for_nb3(self):
        """8K は nb3 のみ受け付け、lite / pro ではエラー (issue 036)"""
        assert validate_resolution("gemini-nano-banana-3", "8K") is None
        assert validate_resolution("gemini-3-pro-image", "8K") is not None
        assert validate_resolution("gemini-3.1-flash-lite-image", "8K") is not None


class TestGenerateImageModel:
    """generate_image のモデル指定テスト (issue 007)"""

    @staticmethod
    def _mock_response(mock_genai):
        mock_client = Mock()
        mock_genai.Client.return_value = mock_client

        mock_image = Mock()
        mock_inline_data = Mock()
        mock_inline_data.mime_type = "image/png"

        mock_part = Mock()
        mock_part.text = None
        mock_part.thought = None
        mock_part.inline_data = mock_inline_data
        mock_part.as_image.return_value = mock_image

        mock_response = Mock()
        mock_response.parts = [mock_part]
        mock_client.models.generate_content.return_value = mock_response
        return mock_client

    @patch("generate_image.genai")
    def test_default_model_is_nb3_id(self, mock_genai):
        """モデル未指定時は nb3 のモデルIDでAPIが呼ばれる"""
        mock_client = self._mock_response(mock_genai)

        with tempfile.TemporaryDirectory() as tmpdir:
            generate_image(prompt="テスト", output_dir=tmpdir)

        call_kwargs = mock_client.models.generate_content.call_args
        assert call_kwargs.kwargs["model"] == "gemini-nano-banana-3"

    @patch("generate_image.genai")
    def test_pro_alias_resolves_to_stable_id(self, mock_genai):
        """pro 指定で stable の gemini-3-pro-image が使われる"""
        mock_client = self._mock_response(mock_genai)

        with tempfile.TemporaryDirectory() as tmpdir:
            generate_image(prompt="テスト", model="pro", output_dir=tmpdir)

        call_kwargs = mock_client.models.generate_content.call_args
        assert call_kwargs.kwargs["model"] == "gemini-3-pro-image"

    @patch("generate_image.genai")
    def test_resolution_defaults_to_model_default(self, mock_genai):
        """解像度未指定時はモデル別デフォルトが使われる (lite=1K)"""
        mock_client = self._mock_response(mock_genai)

        with tempfile.TemporaryDirectory() as tmpdir:
            generate_image(prompt="テスト", model="lite", output_dir=tmpdir)

        call_kwargs = mock_client.models.generate_content.call_args
        image_config = call_kwargs.kwargs["config"].image_config
        assert image_config.image_size == "1K"

    @patch("generate_image.genai")
    def test_lite_with_2k_returns_none(self, mock_genai):
        """lite に 2K を指定するとエラー(None)"""
        self._mock_response(mock_genai)

        with tempfile.TemporaryDirectory() as tmpdir:
            result = generate_image(
                prompt="テスト", model="lite", resolution="2K", output_dir=tmpdir
            )
        assert result == []
        mock_genai.Client.assert_not_called()


class TestMetadataSidecar:
    """JSONメタデータサイドカー出力のテスト (issue 008)"""

    @staticmethod
    def _mock_response(mock_genai, mime_type="image/png"):
        mock_client = Mock()
        mock_genai.Client.return_value = mock_client

        mock_image = Mock()
        mock_inline_data = Mock()
        mock_inline_data.mime_type = mime_type

        mock_part = Mock()
        mock_part.text = None
        mock_part.thought = None
        mock_part.inline_data = mock_inline_data
        mock_part.as_image.return_value = mock_image

        mock_response = Mock()
        mock_response.parts = [mock_part]
        mock_client.models.generate_content.return_value = mock_response
        return mock_client

    @patch("generate_image.genai")
    def test_sidecar_created_next_to_image(self, mock_genai):
        """画像と同じフォルダに {画像名}.json が生成される"""
        self._mock_response(mock_genai)

        with tempfile.TemporaryDirectory() as tmpdir:
            [result] = generate_image(prompt="テスト", output_dir=tmpdir)

            assert result is not None
            sidecar = Path(result + ".json")
            assert sidecar.exists()
            assert sidecar.parent == Path(result).parent

    @patch("generate_image.genai")
    def test_sidecar_records_generation_conditions(self, mock_genai):
        """プロンプト・モデル・解像度・アスペクト比・参照画像が記録される"""
        self._mock_response(mock_genai)

        with tempfile.TemporaryDirectory() as tmpdir:
            [result] = generate_image(
                prompt="夕焼けの海岸線",
                aspect_ratio="1:1",
                output_dir=tmpdir,
                model="lite",
            )

            meta = json.loads(Path(result + ".json").read_text(encoding="utf-8"))
            assert meta["prompt"] == "夕焼けの海岸線"
            assert meta["model"] == "gemini-3.1-flash-lite-image"
            assert meta["model_alias"] == "lite"
            assert meta["resolution"] == "1K"
            assert meta["aspect_ratio"] == "1:1"
            assert meta["reference_images"] == []
            assert meta["mime_type"] == "image/png"
            assert "timestamp" in meta

    @patch("generate_image.genai")
    def test_sidecar_records_reference_images(self, mock_genai):
        """参照画像のパスが記録される"""
        self._mock_response(mock_genai)

        with tempfile.TemporaryDirectory() as tmpdir:
            ref_path = Path(tmpdir) / "ref.png"
            ref_path.touch()

            with patch("generate_image.Image"):
                [result] = generate_image(
                    prompt="背景変更",
                    output_dir=tmpdir,
                    reference_images=[str(ref_path)],
                )

            meta = json.loads(Path(result + ".json").read_text(encoding="utf-8"))
            assert meta["reference_images"] == [str(ref_path)]

    @patch("generate_image.genai")
    def test_sidecar_japanese_is_readable(self, mock_genai):
        """日本語プロンプトが ensure_ascii=False で可読保存される"""
        self._mock_response(mock_genai)

        with tempfile.TemporaryDirectory() as tmpdir:
            [result] = generate_image(prompt="桜と富士山", output_dir=tmpdir)

            raw = Path(result + ".json").read_text(encoding="utf-8")
            assert "桜と富士山" in raw  # エスケープされていない

    @patch("generate_image.genai")
    def test_sidecar_model_alias_passthrough(self, mock_genai):
        """モデルIDを直接指定した場合は model_alias にそのまま記録される"""
        self._mock_response(mock_genai)

        with tempfile.TemporaryDirectory() as tmpdir:
            [result] = generate_image(
                prompt="テスト",
                model="gemini-3.1-flash-image",
                output_dir=tmpdir,
            )

            meta = json.loads(Path(result + ".json").read_text(encoding="utf-8"))
            assert meta["model"] == "gemini-3.1-flash-image"
            assert meta["model_alias"] == "gemini-3.1-flash-image"


def _mock_response_writing_file(mock_genai, mime_type="image/png"):
    """image.save が実際にファイルを書き込むモックレスポンスを構築する"""
    mock_client = Mock()
    mock_genai.Client.return_value = mock_client

    mock_image = Mock()
    mock_image.save.side_effect = lambda p: Path(p).write_bytes(b"fake-image-data")

    mock_inline_data = Mock()
    mock_inline_data.mime_type = mime_type

    mock_part = Mock()
    mock_part.text = None
    mock_part.thought = None
    mock_part.inline_data = mock_inline_data
    mock_part.as_image.return_value = mock_image

    mock_response = Mock()
    mock_response.parts = [mock_part]
    mock_client.models.generate_content.return_value = mock_response
    return mock_client


class TestGalleryDir:
    """ギャラリーストアのパス解決テスト (issue 009)"""

    def test_default_gallery_dir(self, monkeypatch):
        """デフォルトは ~/.ccskill-nanobanana/gallery"""
        monkeypatch.delenv(GALLERY_DIR_ENV, raising=False)
        assert get_gallery_dir() == Path.home() / ".ccskill-nanobanana" / "gallery"

    def test_env_override(self, monkeypatch):
        """環境変数でストアのパスを変更できる"""
        monkeypatch.setenv(GALLERY_DIR_ENV, "/custom/path/gallery")
        assert get_gallery_dir() == Path("/custom/path/gallery")


class TestStoreInGallery:
    """ギャラリーストア蓄積のテスト (issue 009)"""

    def _make_image(self, tmpdir: Path, name: str = "20260702_120000.png") -> Path:
        image_path = tmpdir / name
        image_path.write_bytes(b"fake-image-data")
        return image_path

    def _meta(self, prompt="テスト") -> dict:
        return {
            "model": "gemini-3.1-flash-lite-image",
            "model_alias": "lite",
            "prompt": prompt,
            "resolution": "1K",
            "aspect_ratio": "16:9",
            "reference_images": [],
            "mime_type": "image/png",
            "timestamp": "2026-07-02T12:00:00",
        }

    def test_image_and_sidecar_copied_to_store(self, tmp_path):
        """画像とメタデータJSONがストアへコピーされる"""
        image_path = self._make_image(tmp_path)
        store_in_gallery(image_path, self._meta())

        gallery = get_gallery_dir()
        stored_image = gallery / "images" / image_path.name
        assert stored_image.exists()
        assert stored_image.read_bytes() == b"fake-image-data"
        assert (gallery / "images" / (image_path.name + ".json")).exists()

    def test_index_entry_appended(self, tmp_path):
        """index.json にエントリが追記される"""
        image_path = self._make_image(tmp_path)
        store_in_gallery(image_path, self._meta("夕焼け"))

        index = json.loads(
            (get_gallery_dir() / "index.json").read_text(encoding="utf-8")
        )
        assert len(index["entries"]) == 1
        entry = index["entries"][0]
        assert entry["file"] == f"images/{image_path.name}"
        assert entry["prompt"] == "夕焼け"
        assert entry["model"] == "gemini-3.1-flash-lite-image"
        assert "project_dir" in entry

    def test_multiple_entries_accumulate(self, tmp_path):
        """複数回の生成でエントリが蓄積される"""
        img1 = self._make_image(tmp_path, "20260702_120000.png")
        img2 = self._make_image(tmp_path, "20260702_120100.png")
        store_in_gallery(img1, self._meta("1枚目"))
        store_in_gallery(img2, self._meta("2枚目"))

        index = json.loads(
            (get_gallery_dir() / "index.json").read_text(encoding="utf-8")
        )
        assert len(index["entries"]) == 2

    def test_name_collision_gets_unique_name(self, tmp_path):
        """同名ファイルが既にストアにある場合は一意な名前で保存される"""
        img = self._make_image(tmp_path)
        store_in_gallery(img, self._meta())
        store_in_gallery(img, self._meta())

        index = json.loads(
            (get_gallery_dir() / "index.json").read_text(encoding="utf-8")
        )
        assert len(index["entries"]) == 2
        files = [e["file"] for e in index["entries"]]
        assert len(set(files)) == 2  # 重複しない

    def test_corrupt_index_rebuilt_from_sidecars(self, tmp_path):
        """index.json 破損時はストア内のサイドカーから再構築される"""
        img1 = self._make_image(tmp_path, "20260702_120000.png")
        store_in_gallery(img1, self._meta("既存"))

        # index.json を破壊
        index_path = get_gallery_dir() / "index.json"
        index_path.write_text("{ broken json", encoding="utf-8")

        img2 = self._make_image(tmp_path, "20260702_120100.png")
        store_in_gallery(img2, self._meta("新規"))

        index = json.loads(index_path.read_text(encoding="utf-8"))
        prompts = {e["prompt"] for e in index["entries"]}
        assert prompts == {"既存", "新規"}


class TestGenerateImageStoresGallery:
    """generate_image がギャラリーへ蓄積するテスト (issue 009)"""

    @patch("generate_image.genai")
    def test_generation_stores_to_gallery(self, mock_genai):
        """生成時にストアへ画像とindex.jsonエントリが蓄積される"""
        _mock_response_writing_file(mock_genai)

        with tempfile.TemporaryDirectory() as tmpdir:
            [result] = generate_image(prompt="蓄積テスト", output_dir=tmpdir)

        assert result is not None
        gallery = get_gallery_dir()
        index = json.loads((gallery / "index.json").read_text(encoding="utf-8"))
        assert len(index["entries"]) == 1
        assert index["entries"][0]["prompt"] == "蓄積テスト"
        stored = gallery / index["entries"][0]["file"]
        assert stored.exists()

    @patch("generate_image.genai")
    def test_store_failure_does_not_break_generation(self, mock_genai, monkeypatch):
        """ストアへの蓄積が失敗しても画像生成自体は成功として返る"""
        _mock_response_writing_file(mock_genai)

        def _raise(*args, **kwargs):
            raise OSError("store failed")

        monkeypatch.setattr("generate_image.store_in_gallery", _raise)

        with tempfile.TemporaryDirectory() as tmpdir:
            [result] = generate_image(prompt="テスト", output_dir=tmpdir)

            assert result is not None
            assert Path(result).exists()


class TestGetOutputPathWithMimeType:
    """MIMEタイプ指定付き出力パス生成のテスト"""

    def test_output_path_png(self):
        """PNG MIMEタイプの拡張子"""
        with tempfile.TemporaryDirectory() as tmpdir:
            [output_path] = reserve_output_paths(tmpdir, ["image/png"])
            assert output_path.suffix == ".png"

    def test_output_path_jpeg(self):
        """JPEG MIMEタイプの拡張子"""
        with tempfile.TemporaryDirectory() as tmpdir:
            [output_path] = reserve_output_paths(tmpdir, ["image/jpeg"])
            assert output_path.suffix == ".jpg"

    def test_output_path_webp(self):
        """WebP MIMEタイプの拡張子"""
        with tempfile.TemporaryDirectory() as tmpdir:
            [output_path] = reserve_output_paths(tmpdir, ["image/webp"])
            assert output_path.suffix == ".webp"

    def test_output_path_unknown_defaults_to_png(self):
        """未知のMIMEタイプはPNGにフォールバック"""
        with tempfile.TemporaryDirectory() as tmpdir:
            [output_path] = reserve_output_paths(tmpdir, ["image/unknown"])
            assert output_path.suffix == ".png"


class TestMimeTypeDetection:
    """MIMEタイプ自動検出のテスト"""

    @patch("generate_image.genai")
    def test_jpeg_mime_type_detection(self, mock_genai):
        """JPEG MIMEタイプを検出して.jpg拡張子で保存"""
        mock_client = Mock()
        mock_genai.Client.return_value = mock_client

        mock_image = Mock()
        mock_image.save = Mock()

        mock_inline_data = Mock()
        mock_inline_data.mime_type = "image/jpeg"

        mock_part = Mock()
        mock_part.text = None
        mock_part.thought = None
        mock_part.inline_data = mock_inline_data
        mock_part.as_image.return_value = mock_image

        mock_response = Mock()
        mock_response.parts = [mock_part]
        mock_client.models.generate_content.return_value = mock_response

        with tempfile.TemporaryDirectory() as tmpdir:
            [result] = generate_image(
                prompt="テスト画像",
                resolution="1K",
                aspect_ratio="1:1",
                output_dir=tmpdir
            )

            assert result is not None
            assert result.endswith(".jpg")

    @patch("generate_image.genai")
    def test_webp_mime_type_detection(self, mock_genai):
        """WebP MIMEタイプを検出して.webp拡張子で保存"""
        mock_client = Mock()
        mock_genai.Client.return_value = mock_client

        mock_image = Mock()
        mock_image.save = Mock()

        mock_inline_data = Mock()
        mock_inline_data.mime_type = "image/webp"

        mock_part = Mock()
        mock_part.text = None
        mock_part.thought = None
        mock_part.inline_data = mock_inline_data
        mock_part.as_image.return_value = mock_image

        mock_response = Mock()
        mock_response.parts = [mock_part]
        mock_client.models.generate_content.return_value = mock_response

        with tempfile.TemporaryDirectory() as tmpdir:
            [result] = generate_image(
                prompt="テスト画像",
                resolution="1K",
                aspect_ratio="1:1",
                output_dir=tmpdir
            )

            assert result is not None
            assert result.endswith(".webp")


def _image_part(mime_type="image/png", thought=None, image=None):
    """応答の画像パートのモックを作る(thought は SDK の Part.thought と同じく真偽値か None)"""
    part = Mock()
    part.text = None
    part.thought = thought
    part.inline_data = Mock(mime_type=mime_type)
    part.as_image.return_value = image if image is not None else Mock()
    return part


def _mock_client_with_parts(mock_genai, parts):
    mock_client = Mock()
    mock_genai.Client.return_value = mock_client
    mock_client.models.generate_content.return_value = Mock(parts=parts)
    return mock_client


class TestNanoBanana3:
    """Nano Banana 3 の追加と思考の深さの指定 (issue 036)"""

    def test_parse_args_accepts_8k_and_thinking(self):
        args = parse_args(
            ["プロンプト", "--model", "nb3", "--resolution", "8K", "--thinking", "high"]
        )
        assert args.resolution == "8K"
        assert args.thinking == "high"

    def test_thinking_defaults_to_none(self):
        """省略時はモデルの既定に任せる(送らない)"""
        assert parse_args(["プロンプト"]).thinking is None

    def test_thinking_rejects_unknown_value(self):
        with pytest.raises(SystemExit):
            parse_args(["プロンプト", "--thinking", "low"])

    @pytest.mark.parametrize(
        "model_id, level, ok",
        [
            ("gemini-nano-banana-3", "minimal", True),
            ("gemini-nano-banana-3", "medium", True),
            ("gemini-nano-banana-3", "high", True),
            ("gemini-3.1-flash-lite-image", "minimal", True),
            ("gemini-3.1-flash-lite-image", "high", True),
            ("gemini-3.1-flash-lite-image", "medium", False),
            ("gemini-3-pro-image", "minimal", False),
            ("gemini-3-pro-image", "high", False),
            ("some-future-model", "medium", True),  # 未知のモデルは検証しない
        ],
    )
    def test_validate_thinking(self, model_id, level, ok):
        error = validate_thinking(model_id, level)
        assert (error is None) == ok

    def test_validate_thinking_none_is_always_valid(self):
        assert validate_thinking("gemini-3-pro-image", None) is None

    @patch("generate_image.genai")
    def test_nb3_request(self, mock_genai):
        """nb3 指定で gemini-nano-banana-3・既定 1K・ThinkingConfig が送られる"""
        mock_client = _mock_client_with_parts(mock_genai, [_image_part()])

        with tempfile.TemporaryDirectory() as tmpdir:
            [result] = generate_image(
                prompt="テスト", model="nb3", thinking="high", output_dir=tmpdir
            )

        assert result is not None
        kwargs = mock_client.models.generate_content.call_args.kwargs
        assert kwargs["model"] == "gemini-nano-banana-3"
        config = kwargs["config"]
        assert config.image_config.image_size == "1K"
        assert config.thinking_config.thinking_level == types.ThinkingLevel.HIGH

    @patch("generate_image.genai")
    def test_nb3_8k_request(self, mock_genai):
        mock_client = _mock_client_with_parts(mock_genai, [_image_part()])

        with tempfile.TemporaryDirectory() as tmpdir:
            generate_image(prompt="テスト", model="nb3", resolution="8K", output_dir=tmpdir)

        config = mock_client.models.generate_content.call_args.kwargs["config"]
        assert config.image_config.image_size == "8K"

    @patch("generate_image.genai")
    def test_thinking_config_omitted_when_not_specified(self, mock_genai):
        mock_client = _mock_client_with_parts(mock_genai, [_image_part()])

        with tempfile.TemporaryDirectory() as tmpdir:
            generate_image(prompt="テスト", model="nb3", output_dir=tmpdir)

        config = mock_client.models.generate_content.call_args.kwargs["config"]
        assert config.thinking_config is None

    @pytest.mark.parametrize(
        "model, level", [("pro", "high"), ("lite", "medium")]
    )
    @patch("generate_image.genai")
    def test_unsupported_thinking_is_error(self, mock_genai, model, level, capsys):
        """受け付けない組み合わせは API を呼ばずにエラー(None)"""
        mock_client = _mock_client_with_parts(mock_genai, [_image_part()])

        with tempfile.TemporaryDirectory() as tmpdir:
            result = generate_image(
                prompt="テスト", model=model, thinking=level, output_dir=tmpdir
            )

        assert result == []
        mock_client.models.generate_content.assert_not_called()
        assert "[Error]" in capsys.readouterr().out

    @patch("generate_image.genai")
    def test_thought_parts_are_not_saved(self, mock_genai):
        """思考途中の画像パートは保存せず、最終画像を保存する"""
        thought_image = Mock()
        final_image = Mock()
        _mock_client_with_parts(
            mock_genai,
            [
                _image_part(thought=True, image=thought_image),
                _image_part(thought=None, image=final_image),
            ],
        )

        with tempfile.TemporaryDirectory() as tmpdir:
            [result] = generate_image(prompt="テスト", model="nb3", output_dir=tmpdir)

        assert result is not None
        thought_image.save.assert_not_called()
        final_image.save.assert_called_once()

    @patch("generate_image.genai")
    def test_metadata_records_thinking_level_only_when_specified(self, mock_genai):
        _mock_client_with_parts(mock_genai, [_image_part()])

        with tempfile.TemporaryDirectory() as tmpdir:
            [with_level] = generate_image(
                prompt="テスト", model="nb3", thinking="minimal", output_dir=tmpdir
            )
            meta = json.loads(Path(with_level + ".json").read_text(encoding="utf-8"))
            assert meta["thinking_level"] == "minimal"

        _mock_client_with_parts(mock_genai, [_image_part()])
        with tempfile.TemporaryDirectory() as tmpdir:
            [without_level] = generate_image(prompt="テスト", model="nb3", output_dir=tmpdir)
            meta = json.loads(Path(without_level + ".json").read_text(encoding="utf-8"))
            assert "thinking_level" not in meta


def _rgba_png_bytes() -> bytes:
    """一部が半透明・完全透明の RGBA PNG のバイト列を作る"""
    img = PILImage.new("RGBA", (4, 4), (255, 0, 0, 0))
    img.putpixel((1, 1), (0, 255, 0, 128))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


class TestBackground:
    """透過背景の指定 --background (issue 037)"""

    def test_parse_args_background(self):
        assert parse_args(["プロンプト", "--background", "transparent"]).background == "transparent"
        assert parse_args(["プロンプト"]).background is None

    def test_parse_args_rejects_unknown_background(self):
        with pytest.raises(SystemExit):
            parse_args(["プロンプト", "--background", "white"])

    @pytest.mark.parametrize(
        "model_id, ok",
        [
            ("gemini-nano-banana-3", True),
            ("gemini-3.1-flash-lite-image", False),
            ("gemini-3-pro-image", False),
            ("some-future-model", True),  # 未知のモデルは検証しない
        ],
    )
    def test_background_supported_only_by_nb3(self, model_id, ok):
        error = validate_feature(model_id, "background", "transparent")
        assert (error is None) == ok

    def test_unspecified_option_is_always_valid(self):
        assert validate_feature("gemini-3-pro-image", "background", None) is None

    @pytest.mark.parametrize("model", ["lite", "pro"])
    @patch("generate_image.genai")
    def test_background_on_other_models_is_error(self, mock_genai, model, capsys):
        mock_client = _mock_client_with_parts(mock_genai, [_image_part()])

        with tempfile.TemporaryDirectory() as tmpdir:
            result = generate_image(
                prompt="テスト", model=model, background="auto", output_dir=tmpdir
            )

        assert result == []
        mock_client.models.generate_content.assert_not_called()
        assert "[Error]" in capsys.readouterr().out

    @pytest.mark.parametrize(
        "value, expected",
        [
            ("auto", types.Background.AUTO),
            ("transparent", types.Background.TRANSPARENT),
            ("opaque", types.Background.OPAQUE),
        ],
    )
    @patch("generate_image.genai")
    def test_background_sent_without_output_mime(self, mock_genai, value, expected):
        """ImageConfig.background に列挙値で渡し、出力 MIME は指定しない"""
        mock_client = _mock_client_with_parts(mock_genai, [_image_part()])

        with tempfile.TemporaryDirectory() as tmpdir:
            generate_image(prompt="テスト", model="nb3", background=value, output_dir=tmpdir)

        image_config = mock_client.models.generate_content.call_args.kwargs["config"].image_config
        assert image_config.background == expected
        assert image_config.output_mime_type is None
        assert image_config.image_output_options is None

    @patch("generate_image.genai")
    def test_background_omitted_when_not_specified(self, mock_genai):
        mock_client = _mock_client_with_parts(mock_genai, [_image_part()])

        with tempfile.TemporaryDirectory() as tmpdir:
            generate_image(prompt="テスト", model="nb3", output_dir=tmpdir)

        image_config = mock_client.models.generate_content.call_args.kwargs["config"].image_config
        assert image_config.background is None

    @patch("generate_image.genai")
    def test_rgba_png_saved_with_alpha(self, mock_genai):
        """SDK の実物の Part で RGBA PNG を受け取り、バイト列のまま透過を保って保存する"""
        png = _rgba_png_bytes()
        real_part = types.Part(inline_data=types.Blob(data=png, mime_type="image/png"))
        _mock_client_with_parts(mock_genai, [real_part])

        with tempfile.TemporaryDirectory() as tmpdir:
            [result] = generate_image(
                prompt="テスト", model="nb3", background="transparent", output_dir=tmpdir
            )

            assert result is not None and result.endswith(".png")
            assert Path(result).read_bytes() == png  # 再エンコードされていない
            with PILImage.open(result) as saved:
                assert saved.mode == "RGBA"
                assert saved.getpixel((0, 0)) == (255, 0, 0, 0)
                assert saved.getpixel((1, 1)) == (0, 255, 0, 128)

    @patch("generate_image.genai")
    def test_metadata_records_background_only_when_specified(self, mock_genai):
        _mock_client_with_parts(mock_genai, [_image_part()])
        with tempfile.TemporaryDirectory() as tmpdir:
            [path] = generate_image(
                prompt="テスト", model="nb3", background="opaque", output_dir=tmpdir
            )
            meta = json.loads(Path(path + ".json").read_text(encoding="utf-8"))
            assert meta["background"] == "opaque"

        _mock_client_with_parts(mock_genai, [_image_part()])
        with tempfile.TemporaryDirectory() as tmpdir:
            [path] = generate_image(prompt="テスト", model="nb3", output_dir=tmpdir)
            meta = json.loads(Path(path + ".json").read_text(encoding="utf-8"))
            assert "background" not in meta


FIXED_NOW = datetime(2026, 12, 10, 12, 0, 0)


def _bytes_part(data: bytes, mime_type: str = "image/png"):
    """SDK の実物の Part で、指定したバイト列の画像パートを作る"""
    return types.Part(inline_data=types.Blob(data=data, mime_type=mime_type))


@pytest.fixture
def fixed_now():
    """タイムスタンプを固定し、ファイル名の衝突を再現できるようにする"""
    with patch("generate_image.datetime") as mock_dt:
        mock_dt.now.return_value = FIXED_NOW
        yield


class TestReserveOutputPaths:
    """出力ファイル名の決定と確保 (issue 038)"""

    def test_single_image_keeps_plain_name(self, tmp_path, fixed_now):
        assert reserve_output_paths(str(tmp_path), ["image/png"]) == [
            tmp_path / "20261210_120000.png"
        ]

    def test_multiple_images_are_numbered_in_order(self, tmp_path, fixed_now):
        paths = reserve_output_paths(str(tmp_path), ["image/png", "image/jpeg", "image/png"])
        assert [p.name for p in paths] == [
            "20261210_120000_00.png",
            "20261210_120000_01.jpg",
            "20261210_120000_02.png",
        ]

    def test_single_name_collision_does_not_overwrite(self, tmp_path, fixed_now):
        existing = tmp_path / "20261210_120000.png"
        existing.write_bytes(b"old")

        [path] = reserve_output_paths(str(tmp_path), ["image/png"])

        assert path.name == "20261210_120000_1.png"
        assert existing.read_bytes() == b"old"

    def test_any_numbered_collision_moves_whole_group(self, tmp_path, fixed_now):
        """番号付きのどれか1つでも既存なら、組全体を別の名前にする(組の名前を揃えたまま上書きしない)"""
        existing = tmp_path / "20261210_120000_01.png"
        existing.write_bytes(b"old")

        paths = reserve_output_paths(str(tmp_path), ["image/png", "image/png"])

        assert [p.name for p in paths] == ["20261210_120000_1_00.png", "20261210_120000_1_01.png"]
        assert existing.read_bytes() == b"old"
        assert not (tmp_path / "20261210_120000_00.png").exists()  # 途中まで確保した分は戻す

    def test_consecutive_calls_in_same_second_get_distinct_names(self, tmp_path, fixed_now):
        first = reserve_output_paths(str(tmp_path), ["image/png", "image/png"])
        second = reserve_output_paths(str(tmp_path), ["image/png", "image/png"])
        assert set(first).isdisjoint(second)


class TestMultipleImages:
    """1回の生成で複数の画像が返る場合の保存 (issue 038)"""

    PARTS = [b"layer0-bytes", b"layer1-bytes", b"layer2-bytes"]

    def _response_parts(self):
        thought = types.Part(
            inline_data=types.Blob(data=b"draft", mime_type="image/png"), thought=True
        )
        text = types.Part(text="分解しました")
        return [thought, text] + [_bytes_part(d) for d in self.PARTS]

    @patch("generate_image.genai")
    def test_all_images_saved_in_order(self, mock_genai):
        _mock_client_with_parts(mock_genai, self._response_parts())

        with tempfile.TemporaryDirectory() as tmpdir:
            result = generate_image(prompt="レイヤーに分解", model="nb3", output_dir=tmpdir)

            assert len(result) == 3
            for i, (path, data) in enumerate(zip(result, self.PARTS)):
                assert Path(path).name.endswith(f"_{i:02d}.png")
                assert Path(path).read_bytes() == data

    @patch("generate_image.genai")
    def test_group_metadata_recorded(self, mock_genai):
        _mock_client_with_parts(mock_genai, self._response_parts())

        with tempfile.TemporaryDirectory() as tmpdir:
            result = generate_image(prompt="レイヤーに分解", model="nb3", output_dir=tmpdir)
            metas = [json.loads(Path(r + ".json").read_text(encoding="utf-8")) for r in result]

        group_ids = {m["group_id"] for m in metas}
        assert len(group_ids) == 1 and group_ids != {None} and group_ids != {""}
        assert [m["part_index"] for m in metas] == [0, 1, 2]
        assert all(m["part_count"] == 3 for m in metas)
        assert len({m["timestamp"] for m in metas}) == 1  # 同じ生成として同じ時刻

    @patch("generate_image.genai")
    def test_each_image_is_a_gallery_entry(self, mock_genai):
        _mock_client_with_parts(mock_genai, self._response_parts())

        with tempfile.TemporaryDirectory() as tmpdir:
            generate_image(prompt="レイヤーに分解", model="nb3", output_dir=tmpdir)

        gallery = get_gallery_dir()
        entries = json.loads((gallery / "index.json").read_text(encoding="utf-8"))["entries"]
        assert [e["part_index"] for e in entries] == [0, 1, 2]
        assert len({e["group_id"] for e in entries}) == 1
        assert [(gallery / e["file"]).read_bytes() for e in entries] == self.PARTS

    @patch("generate_image.genai")
    def test_single_image_has_no_group_keys(self, mock_genai):
        _mock_client_with_parts(mock_genai, [_bytes_part(b"only")])

        with tempfile.TemporaryDirectory() as tmpdir:
            [path] = generate_image(prompt="テスト", model="nb3", output_dir=tmpdir)
            meta = json.loads(Path(path + ".json").read_text(encoding="utf-8"))

        assert not {"group_id", "part_index", "part_count"} & meta.keys()

    @patch("generate_image.genai")
    def test_gallery_failure_does_not_stop_other_images(self, mock_genai, monkeypatch, capsys):
        """1枚目のギャラリー蓄積が失敗しても、全画像とメタデータは保存され、残りは蓄積される"""
        import generate_image as gi

        _mock_client_with_parts(mock_genai, self._response_parts())
        real_store = gi.store_in_gallery
        calls = []

        def flaky_store(image_path, metadata):
            calls.append(image_path)
            if len(calls) == 1:
                raise OSError("store failed")
            return real_store(image_path, metadata)

        monkeypatch.setattr("generate_image.store_in_gallery", flaky_store)

        with tempfile.TemporaryDirectory() as tmpdir:
            result = generate_image(prompt="レイヤーに分解", model="nb3", output_dir=tmpdir)
            assert len(result) == 3
            assert all(Path(r).exists() and Path(r + ".json").exists() for r in result)

        assert len(calls) == 3
        assert "[Warning]" in capsys.readouterr().out
        entries = json.loads((get_gallery_dir() / "index.json").read_text(encoding="utf-8"))["entries"]
        assert [e["part_index"] for e in entries] == [1, 2]


class TestMainExitAndOutput:
    """main() の終了コードと標準出力 (issue 038)"""

    @patch("generate_image.genai")
    def test_prints_all_saved_paths(self, mock_genai, monkeypatch, capsys, tmp_path):
        _mock_client_with_parts(mock_genai, [_bytes_part(b"a"), _bytes_part(b"b")])
        monkeypatch.setattr(sys, "argv", ["generate_image.py", "分解", "--model", "nb3", "--output", str(tmp_path)])

        main()  # 成功時は sys.exit しない

        out = capsys.readouterr().out
        saved = sorted(tmp_path.glob("*.png"))
        assert len(saved) == 2
        for path in saved:
            assert f"[Success] 画像を保存しました: {path}" in out

    @patch("generate_image.genai")
    def test_no_image_exits_with_1(self, mock_genai, monkeypatch, tmp_path):
        _mock_client_with_parts(mock_genai, [types.Part(text="画像なし")])
        monkeypatch.setattr(sys, "argv", ["generate_image.py", "テスト", "--output", str(tmp_path)])

        with pytest.raises(SystemExit) as exc:
            main()
        assert exc.value.code == 1


def _png_file(path: Path, size=(8, 8), mode="RGB", fmt="PNG") -> Path:
    PILImage.new(mode, size).save(path, format=fmt)
    return path


def _mpo_file(path: Path) -> Path:
    """先頭が 8x8 の JPEG で、2枚目を持つ MPO ファイル(iPhone の写真などで Pillow が MPO と判定する形式)"""
    first = PILImage.new("RGB", (8, 8), (200, 30, 30))
    first.paste((20, 40, 220), (0, 0, 4, 8))
    second = PILImage.new("RGB", (12, 6))
    first.save(path, format="MPO", save_all=True, append_images=[second])
    return path


@pytest.fixture
def images(tmp_path):
    """編集対象・マスク・参照画像のファイル一式"""
    return {
        "base": _png_file(tmp_path / "base.png"),
        "other": _png_file(tmp_path / "other.png", size=(6, 6)),
        "mask": _png_file(tmp_path / "mask.png", mode="L"),
        "mask_small": _png_file(tmp_path / "mask_small.png", size=(4, 4), mode="L"),
        "mask_jpeg": _png_file(tmp_path / "mask.jpg", mode="L", fmt="JPEG"),
        "base_mpo": _mpo_file(tmp_path / "base_mpo.jpg"),
        "out": tmp_path / "out",
    }


def _call(images, **kwargs):
    """files の名前をパスに置き換えて generate_image を呼ぶ"""
    if "reference_images" in kwargs:
        kwargs["reference_images"] = [str(images[n]) for n in kwargs["reference_images"]]
    if "mask" in kwargs:
        kwargs["mask"] = str(images[kwargs["mask"]])
    kwargs.setdefault("model", "nb3")
    return generate_image(output_dir=str(images["out"]), **kwargs)


class TestTaskAndMaskArgs:
    """--task / --mask と省略可能なプロンプト (issue 039)"""

    def test_prompt_is_optional_for_upscale(self):
        args = parse_args(["--task", "upscale", "--reference", "a.png", "--model", "nb3"])
        assert args.prompt is None
        assert args.task == "upscale"

    def test_task_and_mask_options(self):
        args = parse_args(["プロンプト", "--task", "svg", "--mask", "m.png"])
        assert (args.task, args.mask) == ("svg", "m.png")
        assert parse_args(["プロンプト"]).task is None
        assert parse_args(["プロンプト"]).mask is None

    def test_unknown_task_is_rejected(self):
        with pytest.raises(SystemExit):
            parse_args(["プロンプト", "--task", "layers"])


class TestTaskAndMaskValidation:
    """受け付けない組み合わせは API を呼ばずにエラー (issue 039)"""

    @pytest.mark.parametrize(
        "kwargs, message",
        [
            ({"prompt": "p", "task": "svg", "model": "lite"}, "--task"),
            ({"prompt": "p", "mask": "mask", "reference_images": ["base"], "model": "pro"}, "--mask"),
            ({"prompt": None}, "プロンプト"),
            ({"prompt": "p", "task": "upscale", "reference_images": ["base"]}, "プロンプト"),
            ({"prompt": None, "task": "upscale"}, "--reference"),
            ({"prompt": None, "task": "upscale", "reference_images": ["base"], "aspect_ratio": "1:1"}, "--aspect"),
            ({"prompt": "p", "mask": "mask"}, "--reference"),
            ({"prompt": "p", "mask": "mask_jpeg", "reference_images": ["base"]}, "PNG"),
            ({"prompt": "p", "mask": "mask_small", "reference_images": ["base"]}, "寸法"),
            ({"prompt": None, "task": "upscale", "mask": "mask", "reference_images": ["base"]}, "--mask"),
            ({"prompt": "p", "task": "svg", "mask": "mask", "reference_images": ["base"]}, "--mask"),
            ({"prompt": None, "task": "upscale", "reference_images": ["base"], "thinking": "high"}, "--thinking"),
            ({"prompt": "p", "reference_images": ["other"] * 15}, "14"),
            ({"prompt": "p", "mask": "mask", "reference_images": ["base"] * 14}, "14"),
        ],
    )
    @patch("generate_image.genai")
    def test_invalid_combinations(self, mock_genai, images, capsys, kwargs, message):
        mock_client = _mock_client_with_parts(mock_genai, [_image_part()])

        result = _call(images, **kwargs)

        assert result == []
        mock_client.models.generate_content.assert_not_called()
        out = capsys.readouterr().out
        assert "[Error]" in out and message in out


class TestTaskRequests:
    """--task svg / upscale のリクエスト内容 (issue 039)"""

    @patch("generate_image.genai")
    def test_svg_request_and_metadata(self, mock_genai, images):
        mock_client = _mock_client_with_parts(mock_genai, [_bytes_part(b"png")])

        [path] = _call(images, prompt="ポスター", task="svg")

        kwargs = mock_client.models.generate_content.call_args.kwargs
        image_config = kwargs["config"].image_config
        assert image_config.task == types.ImageTask.SVG_LAYERING
        assert image_config.image_size is None  # 省略時は API の既定 (2K) に任せる
        assert image_config.aspect_ratio == "16:9"
        assert kwargs["contents"] == "ポスター"
        meta = json.loads(Path(path + ".json").read_text(encoding="utf-8"))
        assert meta["task"] == "svg"
        assert meta["resolution"] is None

    @patch("generate_image.genai")
    def test_svg_with_explicit_resolution(self, mock_genai, images):
        mock_client = _mock_client_with_parts(mock_genai, [_bytes_part(b"png")])

        _call(images, prompt="ポスター", task="svg", resolution="4K")

        image_config = mock_client.models.generate_content.call_args.kwargs["config"].image_config
        assert image_config.image_size == "4K"

    @patch("generate_image.genai")
    def test_svg_saved_as_bytes_with_preview(self, mock_genai, images):
        """SVG のパートは Pillow を通さずバイト列のまま .svg で保存され、番号付けの数に入る"""
        svg = b'<svg xmlns="http://www.w3.org/2000/svg"><text>A</text></svg>'
        _mock_client_with_parts(
            mock_genai, [_bytes_part(svg, "image/svg+xml"), _bytes_part(b"preview")]
        )

        result = _call(images, prompt="ポスター", task="svg")

        assert [Path(r).name[-7:] for r in result] == ["_00.svg", "_01.png"]
        assert Path(result[0]).read_bytes() == svg
        assert Path(result[1]).read_bytes() == b"preview"

    @patch("generate_image.genai")
    def test_svg_missing_is_reported(self, mock_genai, images, capsys):
        _mock_client_with_parts(mock_genai, [_bytes_part(b"preview")])

        [path] = _call(images, prompt="ポスター", task="svg")

        assert path.endswith(".png")
        assert "SVG" in capsys.readouterr().out

    @patch("generate_image.genai")
    def test_upscale_sends_only_images(self, mock_genai, images):
        """拡大: 画像だけを送り、aspect_ratio・image_size は送らず、入力順に番号付きで保存する"""
        mock_client = _mock_client_with_parts(
            mock_genai, [_bytes_part(b"up0"), _bytes_part(b"up1"), _bytes_part(b"up2")]
        )

        result = _call(images, prompt=None, task="upscale",
                       reference_images=["base", "other", "mask"])

        kwargs = mock_client.models.generate_content.call_args.kwargs
        contents = kwargs["contents"]
        assert len(contents) == 3
        assert not any(isinstance(c, str) for c in contents)
        assert [c.size for c in contents] == [(8, 8), (6, 6), (8, 8)]  # 入力順
        image_config = kwargs["config"].image_config
        assert image_config.task == types.ImageTask.UPSCALE
        assert image_config.aspect_ratio is None
        assert image_config.image_size is None

        assert [Path(r).read_bytes() for r in result] == [b"up0", b"up1", b"up2"]
        meta = json.loads(Path(result[0] + ".json").read_text(encoding="utf-8"))
        assert meta["task"] == "upscale"
        assert meta["prompt"] is None
        assert meta["aspect_ratio"] is None
        assert meta["resolution"] is None


class TestAspectResolution:
    """--aspect 省略時の扱い (issue 039)"""

    @patch("generate_image.genai")
    def test_reference_without_aspect_sends_no_aspect(self, mock_genai, images):
        mock_client = _mock_client_with_parts(mock_genai, [_bytes_part(b"x")])

        [path] = _call(images, prompt="編集", reference_images=["base"])

        image_config = mock_client.models.generate_content.call_args.kwargs["config"].image_config
        assert image_config.aspect_ratio is None
        meta = json.loads(Path(path + ".json").read_text(encoding="utf-8"))
        assert meta["aspect_ratio"] is None

    @patch("generate_image.genai")
    def test_no_reference_defaults_to_16_9(self, mock_genai, images):
        mock_client = _mock_client_with_parts(mock_genai, [_bytes_part(b"x")])

        _call(images, prompt="生成")

        image_config = mock_client.models.generate_content.call_args.kwargs["config"].image_config
        assert image_config.aspect_ratio == "16:9"


class TestMaskRequest:
    """--mask の送信内容 (issue 039)"""

    @patch("generate_image.genai")
    def test_mask_contents_order_and_metadata(self, mock_genai, images):
        mock_client = _mock_client_with_parts(mock_genai, [_bytes_part(b"edited")])

        [path] = _call(images, prompt="空を夕焼けに", mask="mask",
                       reference_images=["base", "other"])

        contents = mock_client.models.generate_content.call_args.kwargs["contents"]
        assert len(contents) == 4
        base, mask, other, prompt = contents
        assert base.image_metadata.reference_type == types.ImageReferenceType.BASE_IMAGE
        assert base.inline_data.data == images["base"].read_bytes()
        assert base.inline_data.mime_type == "image/png"
        assert mask.image_metadata.reference_type == types.ImageReferenceType.MASK
        assert mask.inline_data.data == images["mask"].read_bytes()
        assert mask.inline_data.mime_type == "image/png"
        assert other.size == (6, 6)  # 2枚目以降は従来どおり PIL 画像のまま
        assert prompt == "空を夕焼けに"

        meta = json.loads(Path(path + ".json").read_text(encoding="utf-8"))
        assert meta["mask"] == str(images["mask"])
        assert "task" not in meta


class TestResponseEdgeCases:
    """ブロックされた応答・空の画像パート (issue 039)"""

    @pytest.mark.parametrize(
        "response, reason",
        [
            (
                types.GenerateContentResponse(
                    prompt_feedback=types.GenerateContentResponsePromptFeedback(
                        block_reason=types.BlockedReason.SAFETY
                    )
                ),
                "SAFETY",
            ),
            (
                types.GenerateContentResponse(
                    candidates=[types.Candidate(
                        finish_reason=types.FinishReason.IMAGE_SAFETY,
                        finish_message="blocked by image safety",
                    )]
                ),
                "IMAGE_SAFETY",
            ),
        ],
    )
    @patch("generate_image.genai")
    def test_blocked_response_is_error_with_reason(self, mock_genai, images, capsys, response, reason):
        mock_client = Mock()
        mock_genai.Client.return_value = mock_client
        mock_client.models.generate_content.return_value = response

        result = _call(images, prompt="テスト", background="transparent")

        assert result == []
        out = capsys.readouterr().out
        assert "[Error]" in out and reason in out

    @patch("generate_image.genai")
    def test_empty_image_part_is_skipped(self, mock_genai, images):
        _mock_client_with_parts(
            mock_genai, [_bytes_part(b""), _bytes_part(b"real")]
        )

        result = _call(images, prompt="テスト")

        assert [Path(r).read_bytes() for r in result] == [b"real"]
        assert Path(result[0]).name.count("_") == 1  # 1枚扱いで番号なし
        assert sorted(p.name for p in images["out"].iterdir() if p.suffix == ".png") == [
            Path(result[0]).name
        ]  # 空ファイルを確保していない


class TestInputLimitAndMpo:
    """入力画像の上限と MPO の編集対象 (issue 039 の追加修正)"""

    @patch("generate_image.genai")
    def test_14_images_including_mask_is_accepted(self, mock_genai, images):
        """参照画像 13 枚とマスクの合計 14 枚までは送れる"""
        mock_client = _mock_client_with_parts(mock_genai, [_bytes_part(b"x")])

        _call(images, prompt="p", mask="mask", reference_images=["base"] * 13)

        mock_client.models.generate_content.assert_called_once()

    @patch("generate_image.genai")
    def test_mpo_base_image_sent_as_png_of_first_frame(self, mock_genai, images):
        """MPO の編集対象は、先頭の画像を PNG に変換して送る(画素と寸法は変わらない)"""
        mock_client = _mock_client_with_parts(mock_genai, [_bytes_part(b"x")])

        _call(images, prompt="p", mask="mask", reference_images=["base_mpo"])

        base = mock_client.models.generate_content.call_args.kwargs["contents"][0]
        assert base.image_metadata.reference_type == types.ImageReferenceType.BASE_IMAGE
        assert base.inline_data.mime_type == "image/png"
        with PILImage.open(io.BytesIO(base.inline_data.data)) as sent, \
                PILImage.open(images["base_mpo"]) as original:
            assert sent.format == "PNG"
            assert sent.size == original.size == (8, 8)
            assert sent.convert("RGB").tobytes() == original.convert("RGB").tobytes()

    @patch("generate_image.genai")
    def test_jpeg_base_image_sent_as_is(self, mock_genai, images, tmp_path):
        """PNG / JPEG / WEBP の編集対象は従来どおりバイト列のまま送る"""
        jpeg = _png_file(tmp_path / "base.jpg", fmt="JPEG")
        images["base_jpeg"] = jpeg
        mock_client = _mock_client_with_parts(mock_genai, [_bytes_part(b"x")])

        _call(images, prompt="p", mask="mask", reference_images=["base_jpeg"])

        base = mock_client.models.generate_content.call_args.kwargs["contents"][0]
        assert base.inline_data.mime_type == "image/jpeg"
        assert base.inline_data.data == jpeg.read_bytes()

    def test_main_rejects_15_references(self, monkeypatch, tmp_path):
        """main() から呼んでも上限が効く(検証は generate_image 側で行う)"""
        ref = _png_file(tmp_path / "r.png")
        argv = ["generate_image.py", "p", "--output", str(tmp_path / "out")]
        for _ in range(15):
            argv += ["--reference", str(ref)]
        monkeypatch.setattr(sys, "argv", argv)

        with patch("generate_image.genai") as mock_genai:
            with pytest.raises(SystemExit) as exc:
                main()
        assert exc.value.code == 1
        mock_genai.Client.assert_not_called()


def _jpeg_with_orientation(path: Path, orientation: int, fmt: str = "JPEG") -> Path:
    """横 16 x 縦 8 の画素に EXIF の Orientation を付けた画像(左半分と右半分で色が違う)"""
    img = PILImage.new("RGB", (16, 8), (220, 20, 20))
    img.paste((20, 20, 220), (8, 0, 16, 8))
    exif = PILImage.Exif()
    exif[0x0112] = orientation
    if fmt == "MPO":
        img.save(path, format="MPO", save_all=True, append_images=[PILImage.new("RGB", (4, 4))], exif=exif)
    else:
        img.save(path, format=fmt, exif=exif)
    return path


class TestSaveFailure:
    """保存途中の失敗 (レビュー指摘 1)"""

    @staticmethod
    def _flaky_save(fail_on: int):
        real_save = types.Image.save
        calls = {"n": 0}

        def save(self, location):
            calls["n"] += 1
            if calls["n"] == fail_on:
                Path(location).write_bytes(b"partial")  # 途中まで書いて失敗した状態
                raise OSError("No space left on device")
            return real_save(self, location)
        return save

    @patch("generate_image.genai")
    def test_written_images_kept_and_rest_removed(self, mock_genai, tmp_path):
        _mock_client_with_parts(mock_genai, [_bytes_part(d) for d in (b"a", b"b", b"c")])
        out = tmp_path / "out"

        with patch.object(types.Image, "save", self._flaky_save(fail_on=2)):
            with pytest.raises(gi_module.ImageSaveError) as exc:
                generate_image(prompt="p", model="nb3", output_dir=str(out))

        files = sorted(p.name for p in out.iterdir())
        assert len(files) == 2  # 1枚目の画像とそのメタデータだけが残る
        [saved] = exc.value.saved_paths
        assert Path(saved).read_bytes() == b"a"
        assert Path(saved + ".json").exists()
        assert "No space left on device" in str(exc.value)
        entries = json.loads((get_gallery_dir() / "index.json").read_text(encoding="utf-8"))["entries"]
        assert [e["part_index"] for e in entries] == [0]

    @patch("generate_image.genai")
    def test_main_reports_error_and_exits_1(self, mock_genai, tmp_path, monkeypatch, capsys):
        _mock_client_with_parts(mock_genai, [_bytes_part(b"a"), _bytes_part(b"b")])
        monkeypatch.setattr(sys, "argv", ["generate_image.py", "p", "--model", "nb3", "--output", str(tmp_path)])

        with patch.object(types.Image, "save", self._flaky_save(fail_on=2)):
            with pytest.raises(SystemExit) as exc:
                main()

        assert exc.value.code == 1
        out = capsys.readouterr().out
        assert "[Success] 画像を保存しました" in out
        assert "[Error]" in out and "No space left on device" in out

    def test_reserve_cleans_up_on_other_errors(self, tmp_path, monkeypatch):
        """FileExistsError 以外の例外では、確保済みのファイルを消してから例外を上げる"""
        real_open = Path.open
        calls = {"n": 0}

        def flaky_open(self, *args, **kwargs):
            calls["n"] += 1
            if calls["n"] == 2:
                raise PermissionError("denied")
            return real_open(self, *args, **kwargs)

        monkeypatch.setattr(Path, "open", flaky_open)
        with pytest.raises(PermissionError):
            reserve_output_paths(str(tmp_path), ["image/png", "image/png", "image/png"])
        assert list(tmp_path.iterdir()) == []


class TestExifOrientation:
    """編集対象の EXIF の向き (レビュー指摘 3)"""

    @pytest.mark.parametrize("fmt", ["JPEG", "MPO"])
    @patch("generate_image.genai")
    def test_rotated_base_sent_as_displayed_png(self, mock_genai, images, tmp_path, fmt):
        base = _jpeg_with_orientation(tmp_path / f"rot_{fmt}.jpg", 6, fmt)
        mask = _png_file(tmp_path / "mask_display.png", size=(8, 16), mode="L")  # 表示どおりの向き
        images.update(rot=base, mask_display=mask)
        mock_client = _mock_client_with_parts(mock_genai, [_bytes_part(b"x")])

        _call(images, prompt="p", mask="mask_display", reference_images=["rot"])

        sent = mock_client.models.generate_content.call_args.kwargs["contents"][0]
        assert sent.inline_data.mime_type == "image/png"
        with PILImage.open(io.BytesIO(sent.inline_data.data)) as got, PILImage.open(base) as original:
            expected = PILImageOps.exif_transpose(original)
            assert got.size == expected.size == (8, 16)
            assert got.convert("RGB").tobytes() == expected.convert("RGB").tobytes()

    @patch("generate_image.genai")
    def test_mask_compared_with_displayed_size(self, mock_genai, images, tmp_path, capsys):
        """生の画素の向き(16x8)のマスクは、表示どおりの向き(8x16)と違うのでエラー"""
        images["rot"] = _jpeg_with_orientation(tmp_path / "rot.jpg", 6)
        images["mask_raw"] = _png_file(tmp_path / "mask_raw.png", size=(16, 8), mode="L")
        mock_client = _mock_client_with_parts(mock_genai, [_bytes_part(b"x")])

        assert _call(images, prompt="p", mask="mask_raw", reference_images=["rot"]) == []
        mock_client.models.generate_content.assert_not_called()
        assert "8x16" in capsys.readouterr().out

    @patch("generate_image.genai")
    def test_orientation_1_sent_as_is(self, mock_genai, images, tmp_path):
        base = _jpeg_with_orientation(tmp_path / "upright.jpg", 1)
        images.update(upright=base, mask_wide=_png_file(tmp_path / "mw.png", size=(16, 8), mode="L"))
        mock_client = _mock_client_with_parts(mock_genai, [_bytes_part(b"x")])

        _call(images, prompt="p", mask="mask_wide", reference_images=["upright"])

        sent = mock_client.models.generate_content.call_args.kwargs["contents"][0]
        assert sent.inline_data.mime_type == "image/jpeg"
        assert sent.inline_data.data == base.read_bytes()


class TestImagePartMime:
    """MIME のない画像パートと MIME の付加情報 (レビュー指摘 6・7)"""

    @patch("generate_image.genai")
    def test_part_without_mime_saved_as_png(self, mock_genai, images, capsys):
        part = types.Part(inline_data=types.Blob(data=b"no-mime"))
        _mock_client_with_parts(mock_genai, [part])

        [path] = _call(images, prompt="p")

        assert path.endswith(".png")
        assert Path(path).read_bytes() == b"no-mime"
        assert json.loads(Path(path + ".json").read_text(encoding="utf-8"))["mime_type"] == "image/png"
        assert "MIME" in capsys.readouterr().out

    @patch("generate_image.genai")
    def test_part_without_data_is_skipped_with_accurate_warning(self, mock_genai, images, capsys):
        part = types.Part(inline_data=types.Blob(mime_type="image/png"))
        _mock_client_with_parts(mock_genai, [part, _bytes_part(b"ok")])

        [path] = _call(images, prompt="p")

        assert Path(path).read_bytes() == b"ok"
        assert "データ" in capsys.readouterr().out

    @pytest.mark.parametrize(
        "mime, ext",
        [("image/svg+xml; charset=utf-8", ".svg"), ("IMAGE/JPEG", ".jpg"), ("image/png ; q=1", ".png")],
    )
    @patch("generate_image.genai")
    def test_mime_parameters_and_case_are_ignored(self, mock_genai, images, capsys, mime, ext):
        _mock_client_with_parts(mock_genai, [_bytes_part(b"data", mime)])

        [path] = _call(images, prompt="p", task="svg" if ext == ".svg" else None)

        assert path.endswith(ext)
        assert Path(path).read_bytes() == b"data"
        assert "SVG は返りませんでした" not in capsys.readouterr().out


class TestUpscaleSourceImage:
    """拡大の入力と出力の対応 (レビュー指摘 8)"""

    @patch("generate_image.genai")
    def test_source_image_recorded_when_counts_match(self, mock_genai, images):
        _mock_client_with_parts(mock_genai, [_bytes_part(b"u0"), _bytes_part(b"u1")])

        result = _call(images, prompt=None, task="upscale", reference_images=["base", "other"])

        sources = [json.loads(Path(r + ".json").read_text(encoding="utf-8"))["source_image"] for r in result]
        assert sources == [str(images["base"]), str(images["other"])]

    @patch("generate_image.genai")
    def test_count_mismatch_warns_and_omits_source(self, mock_genai, images, capsys):
        _mock_client_with_parts(mock_genai, [_bytes_part(b"u0")])

        [path] = _call(images, prompt=None, task="upscale", reference_images=["base", "other"])

        assert "source_image" not in json.loads(Path(path + ".json").read_text(encoding="utf-8"))
        out = capsys.readouterr().out
        assert "[Warning]" in out and "1" in out and "2" in out
