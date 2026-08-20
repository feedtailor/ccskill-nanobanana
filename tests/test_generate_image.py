"""
Nano Banana Pro 画像生成スクリプトのテスト
"""

import json
import os
import sys
import tempfile
from pathlib import Path
from urllib.error import URLError
from unittest.mock import Mock, patch, MagicMock

import pytest

# テスト対象モジュールのパスを追加
sys.path.insert(0, str(Path(__file__).parent.parent))

from generate_image import (
    generate_image,
    parse_args,
    get_output_path,
    get_gallery_dir,
    load_index,
    store_in_gallery,
    resolve_model,
    validate_resolution,
    DEFAULT_MODEL,
    DEFAULT_ASPECT_RATIO,
    DEFAULT_OUTPUT_DIR,
    GALLERY_DIR_ENV,
    MIME_TO_EXT,
    MODEL_ALIASES,
    MODEL_RESOLUTIONS,
    MODEL_DEFAULT_RESOLUTION,
    ATLAS_DEFAULT_MODEL,
    DEFAULT_PROVIDER,
)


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
        assert args.aspect == DEFAULT_ASPECT_RATIO
        assert args.output == DEFAULT_OUTPUT_DIR
        assert args.model == DEFAULT_MODEL
        assert args.provider == DEFAULT_PROVIDER

    def test_with_atlas_provider(self):
        """Atlas providerを明示できる"""
        args = parse_args(["プロンプト", "--provider", "atlas"])
        assert args.provider == "atlas"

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
            output_path = get_output_path(str(output_dir))
            assert output_dir.exists()
            assert output_path.parent == output_dir

    def test_filename_format(self):
        """ファイル名がタイムスタンプ形式である"""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = get_output_path(tmpdir)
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
        mock_part.inline_data = mock_inline_data
        mock_part.as_image.return_value = mock_image

        mock_response = Mock()
        mock_response.parts = [mock_part]
        mock_client.models.generate_content.return_value = mock_response

        with tempfile.TemporaryDirectory() as tmpdir:
            result = generate_image(
                prompt="テスト画像",
                resolution="1K",
                aspect_ratio="1:1",
                output_dir=tmpdir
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
            assert result is None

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
        mock_part.inline_data = mock_inline_data
        mock_part.as_image.return_value = mock_image

        mock_response = Mock()
        mock_response.parts = [mock_part]
        mock_client.models.generate_content.return_value = mock_response

        with tempfile.TemporaryDirectory() as tmpdir:
            # ダミーの参照画像ファイルを作成
            ref_image_path = Path(tmpdir) / "reference.png"
            ref_image_path.touch()

            result = generate_image(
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
            assert result is None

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

    def test_default_model_is_lite(self):
        """デフォルトモデルは lite (Nano Banana 2 Lite)"""
        assert DEFAULT_MODEL == "lite"

    def test_default_aspect_ratio(self):
        assert DEFAULT_ASPECT_RATIO == "16:9"

    def test_default_output_dir(self):
        assert DEFAULT_OUTPUT_DIR == "./generated_images"


class TestModelOption:
    """モデルオプションのテスト (issue 007)"""

    def test_model_aliases(self):
        """lite / pro エイリアスが正しいモデルIDに対応"""
        assert MODEL_ALIASES["lite"] == "gemini-3.1-flash-lite-image"
        assert MODEL_ALIASES["pro"] == "gemini-3-pro-image"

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

    def test_default_resolution_per_model(self):
        """モデル別デフォルト解像度: lite=1K, pro=2K"""
        assert MODEL_DEFAULT_RESOLUTION["gemini-3.1-flash-lite-image"] == "1K"
        assert MODEL_DEFAULT_RESOLUTION["gemini-3-pro-image"] == "2K"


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
        mock_part.inline_data = mock_inline_data
        mock_part.as_image.return_value = mock_image

        mock_response = Mock()
        mock_response.parts = [mock_part]
        mock_client.models.generate_content.return_value = mock_response
        return mock_client

    @patch("generate_image.genai")
    def test_default_model_is_lite_id(self, mock_genai):
        """モデル未指定時は lite のモデルIDでAPIが呼ばれる"""
        mock_client = self._mock_response(mock_genai)

        with tempfile.TemporaryDirectory() as tmpdir:
            generate_image(prompt="テスト", output_dir=tmpdir)

        call_kwargs = mock_client.models.generate_content.call_args
        assert call_kwargs.kwargs["model"] == "gemini-3.1-flash-lite-image"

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
            generate_image(prompt="テスト", output_dir=tmpdir)

        call_kwargs = mock_client.models.generate_content.call_args
        image_config = call_kwargs.kwargs["config"].image_config
        assert image_config.image_size == "1K"

    @patch("generate_image.genai")
    def test_lite_with_2k_returns_none(self, mock_genai):
        """lite に 2K を指定するとエラー(None)"""
        self._mock_response(mock_genai)

        with tempfile.TemporaryDirectory() as tmpdir:
            result = generate_image(
                prompt="テスト", resolution="2K", output_dir=tmpdir
            )
        assert result is None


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
            result = generate_image(prompt="テスト", output_dir=tmpdir)

            assert result is not None
            sidecar = Path(result + ".json")
            assert sidecar.exists()
            assert sidecar.parent == Path(result).parent

    @patch("generate_image.genai")
    def test_sidecar_records_generation_conditions(self, mock_genai):
        """プロンプト・モデル・解像度・アスペクト比・参照画像が記録される"""
        self._mock_response(mock_genai)

        with tempfile.TemporaryDirectory() as tmpdir:
            result = generate_image(
                prompt="夕焼けの海岸線",
                aspect_ratio="1:1",
                output_dir=tmpdir,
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
                result = generate_image(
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
            result = generate_image(prompt="桜と富士山", output_dir=tmpdir)

            raw = Path(result + ".json").read_text(encoding="utf-8")
            assert "桜と富士山" in raw  # エスケープされていない

    @patch("generate_image.genai")
    def test_sidecar_model_alias_passthrough(self, mock_genai):
        """モデルIDを直接指定した場合は model_alias にそのまま記録される"""
        self._mock_response(mock_genai)

        with tempfile.TemporaryDirectory() as tmpdir:
            result = generate_image(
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
            result = generate_image(prompt="蓄積テスト", output_dir=tmpdir)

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
            result = generate_image(prompt="テスト", output_dir=tmpdir)

            assert result is not None
            assert Path(result).exists()


class TestGetOutputPathWithMimeType:
    """MIMEタイプ指定付き出力パス生成のテスト"""

    def test_output_path_png(self):
        """PNG MIMEタイプの拡張子"""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = get_output_path(tmpdir, "image/png")
            assert output_path.suffix == ".png"

    def test_output_path_jpeg(self):
        """JPEG MIMEタイプの拡張子"""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = get_output_path(tmpdir, "image/jpeg")
            assert output_path.suffix == ".jpg"

    def test_output_path_webp(self):
        """WebP MIMEタイプの拡張子"""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = get_output_path(tmpdir, "image/webp")
            assert output_path.suffix == ".webp"

    def test_output_path_unknown_defaults_to_png(self):
        """未知のMIMEタイプはPNGにフォールバック"""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = get_output_path(tmpdir, "image/unknown")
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
        mock_part.inline_data = mock_inline_data
        mock_part.as_image.return_value = mock_image

        mock_response = Mock()
        mock_response.parts = [mock_part]
        mock_client.models.generate_content.return_value = mock_response

        with tempfile.TemporaryDirectory() as tmpdir:
            result = generate_image(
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
        mock_part.inline_data = mock_inline_data
        mock_part.as_image.return_value = mock_image

        mock_response = Mock()
        mock_response.parts = [mock_part]
        mock_client.models.generate_content.return_value = mock_response

        with tempfile.TemporaryDirectory() as tmpdir:
            result = generate_image(
                prompt="テスト画像",
                resolution="1K",
                aspect_ratio="1:1",
                output_dir=tmpdir
            )

            assert result is not None
            assert result.endswith(".webp")


class _FakeResponse:
    def __init__(self, body, content_type="application/json"):
        self.body = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.headers = {"Content-Type": content_type}

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        return False

    def read(self):
        return self.body


class TestAtlasProvider:
    def test_missing_key_fails_before_request(self, monkeypatch, capsys):
        monkeypatch.delenv("ATLASCLOUD_API_KEY", raising=False)
        monkeypatch.delenv("ATLAS_CLOUD_API_KEY", raising=False)

        with patch("generate_image.urlopen") as mock_urlopen:
            result = generate_image("test", provider="atlas", aspect_ratio="1:1")

        assert result is None
        assert "ATLASCLOUD_API_KEY" in capsys.readouterr().out
        mock_urlopen.assert_not_called()

    def test_reference_images_are_rejected_before_request(
        self, monkeypatch, tmp_path, capsys
    ):
        monkeypatch.setenv("ATLASCLOUD_API_KEY", "test-key")
        reference = tmp_path / "reference.png"
        reference.write_bytes(b"image")

        with patch("generate_image.urlopen") as mock_urlopen:
            result = generate_image(
                "test",
                provider="atlas",
                aspect_ratio="1:1",
                reference_images=[str(reference)],
            )

        assert result is None
        assert "text-to-image only" in capsys.readouterr().out
        mock_urlopen.assert_not_called()

    def test_unverified_atlas_model_is_rejected(self, monkeypatch, capsys):
        monkeypatch.setenv("ATLASCLOUD_API_KEY", "test-key")

        with patch("generate_image.urlopen") as mock_urlopen:
            result = generate_image(
                "test",
                provider="atlas",
                model="another/image-model",
                aspect_ratio="1:1",
            )

        assert result is None
        assert ATLAS_DEFAULT_MODEL in capsys.readouterr().out
        mock_urlopen.assert_not_called()

    @patch("generate_image.time.sleep")
    @patch("generate_image.urlopen")
    def test_post_is_not_retried_when_result_get_recovers(
        self, mock_urlopen, mock_sleep, monkeypatch, tmp_path
    ):
        monkeypatch.setenv("ATLASCLOUD_API_KEY", "test-key")
        mock_urlopen.side_effect = [
            _FakeResponse(
                {
                    "id": "prediction-1",
                    "status": "queued",
                    "urls": {"result": "https://api.example/result/prediction-1"},
                }
            ),
            URLError("temporary polling failure"),
            _FakeResponse(
                {
                    "id": "prediction-1",
                    "status": "succeeded",
                    "output": ["https://cdn.example/image.png"],
                }
            ),
            _FakeResponse(b"fake-png", "image/png"),
        ]

        result = generate_image(
            "a paper-cut mountain landscape",
            provider="atlas",
            model=ATLAS_DEFAULT_MODEL,
            resolution="1K",
            aspect_ratio="1:1",
            output_dir=str(tmp_path),
        )

        assert result is not None
        assert Path(result).read_bytes() == b"fake-png"
        metadata = json.loads(Path(result + ".json").read_text(encoding="utf-8"))
        assert metadata["provider"] == "atlas"
        assert metadata["model"] == ATLAS_DEFAULT_MODEL
        assert metadata["aspect_ratio"] == "1:1"

        requests = [call.args[0] for call in mock_urlopen.call_args_list]
        post_requests = [
            request
            for request in requests
            if hasattr(request, "get_method") and request.get_method() == "POST"
        ]
        assert len(post_requests) == 1
        authorized_gets = [
            request
            for request in requests
            if hasattr(request, "get_method")
            and request.get_method() == "GET"
            and request.get_header("Authorization")
        ]
        assert authorized_gets
        assert all(
            request.full_url.startswith(
                "https://api.atlascloud.ai/api/v1/model/result/"
            )
            for request in authorized_gets
        )
        assert all(request.get_header("User-agent") for request in requests)
        submitted = json.loads(post_requests[0].data.decode("utf-8"))
        assert submitted == {
            "model": ATLAS_DEFAULT_MODEL,
            "prompt": "a paper-cut mountain landscape",
            "size": "1024*1024",
            "num_images": 1,
        }
        assert mock_sleep.call_count >= 1
