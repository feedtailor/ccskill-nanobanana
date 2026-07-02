"""install.sh とディスパッチャ ccskill-nanobanana のテスト (issue 011)

HOME を一時ディレクトリに差し替えて実行するため、実環境の
~/.local/bin / ~/.claude/skills / ~/.ccskill-nanobanana には触れない。
pip install は CCSKILL_NANOBANANA_INSTALL_SKIP_DEPS=1 でスキップする
(venv はリポジトリに構築済みのものをディスパッチャが使う)。
"""

import os
import subprocess
from pathlib import Path

import pytest

REPO_DIR = Path(__file__).parent.parent
INSTALL_SH = REPO_DIR / "install.sh"
DISPATCHER = REPO_DIR / "ccskill-nanobanana"


def _env(home: Path) -> dict:
    env = dict(os.environ)
    env["HOME"] = str(home)
    env["CCSKILL_NANOBANANA_INSTALL_SKIP_DEPS"] = "1"
    # ギャラリーストアも一時 HOME 配下に隔離
    env["CCSKILL_NANOBANANA_GALLERY_DIR"] = str(home / ".ccskill-nanobanana/gallery")
    return env


def _run_install(home: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["bash", str(INSTALL_SH), *args],
        capture_output=True,
        text=True,
        env=_env(home),
        cwd=REPO_DIR,
        timeout=120,
    )


def _run_dispatcher(home: Path, *args: str, cwd: Path | None = None) -> subprocess.CompletedProcess:
    """インストール済み symlink 経由でディスパッチャを実行する"""
    link = home / ".local/bin/ccskill-nanobanana"
    return subprocess.run(
        [str(link), *args],
        capture_output=True,
        text=True,
        env=_env(home),
        cwd=cwd or home,
        timeout=120,
    )


@pytest.fixture
def installed_home(tmp_path: Path) -> Path:
    """install.sh 実行済みの一時 HOME"""
    proc = _run_install(tmp_path)
    assert proc.returncode == 0, f"install.sh failed:\n{proc.stdout}\n{proc.stderr}"
    return tmp_path


class TestInstallScript:
    def test_install_exits_zero(self, tmp_path):
        proc = _run_install(tmp_path)
        assert proc.returncode == 0, f"stdout:\n{proc.stdout}\nstderr:\n{proc.stderr}"

    def test_creates_bin_symlink(self, installed_home):
        link = installed_home / ".local/bin/ccskill-nanobanana"
        assert link.is_symlink()
        assert link.resolve() == DISPATCHER.resolve()

    def test_creates_user_skill_symlink(self, installed_home):
        link = installed_home / ".claude/skills/ccskill-nanobanana"
        assert link.is_symlink()
        # symlink 経由で SKILL.md が解決できる(= Claude Code が認識できる)
        assert (link / "SKILL.md").is_file()
        assert link.resolve() == (REPO_DIR / ".claude/skills/ccskill-nanobanana").resolve()

    def test_idempotent_rerun(self, installed_home):
        proc = _run_install(installed_home)
        assert proc.returncode == 0, f"stdout:\n{proc.stdout}\nstderr:\n{proc.stderr}"
        assert (installed_home / ".local/bin/ccskill-nanobanana").is_symlink()
        assert (installed_home / ".claude/skills/ccskill-nanobanana").is_symlink()

    def test_refuses_foreign_skill_dir(self, tmp_path):
        """SKILL.md を持たない実体ディレクトリが既にある場合は壊さずエラー"""
        foreign = tmp_path / ".claude/skills/ccskill-nanobanana"
        foreign.mkdir(parents=True)
        (foreign / "keep.txt").write_text("do not delete")
        proc = _run_install(tmp_path)
        assert proc.returncode != 0
        assert (foreign / "keep.txt").exists()

    def test_replaces_stale_skill_copy(self, tmp_path):
        """SKILL.md を持つ実体ディレクトリ(過去の手動コピー)は symlink に置換する"""
        stale = tmp_path / ".claude/skills/ccskill-nanobanana"
        stale.mkdir(parents=True)
        (stale / "SKILL.md").write_text("# old copy")
        proc = _run_install(tmp_path)
        assert proc.returncode == 0, f"stdout:\n{proc.stdout}\nstderr:\n{proc.stderr}"
        assert (tmp_path / ".claude/skills/ccskill-nanobanana").is_symlink()


class TestMigrationFromV1:
    """旧バージョン (nano-banana-pro) からのマイグレーションテスト"""

    def test_old_skill_symlink_replaced(self, tmp_path):
        """旧スキル名の symlink は削除され、新名称で登録される"""
        old_target = tmp_path / "somewhere/nano-banana-pro"
        old_target.mkdir(parents=True)
        (old_target / "SKILL.md").write_text("# old skill")
        old_link = tmp_path / ".claude/skills/nano-banana-pro"
        old_link.parent.mkdir(parents=True)
        old_link.symlink_to(old_target)

        proc = _run_install(tmp_path)
        assert proc.returncode == 0, f"stdout:\n{proc.stdout}\nstderr:\n{proc.stderr}"
        assert not old_link.exists()
        assert (tmp_path / ".claude/skills/ccskill-nanobanana").is_symlink()

    def test_old_skill_copy_replaced(self, tmp_path):
        """旧スキル名の実体コピー(SKILL.md あり)も削除される"""
        old_copy = tmp_path / ".claude/skills/nano-banana-pro"
        old_copy.mkdir(parents=True)
        (old_copy / "SKILL.md").write_text("# old copy")

        proc = _run_install(tmp_path)
        assert proc.returncode == 0
        assert not old_copy.exists()

    def test_unrelated_old_name_dir_kept(self, tmp_path):
        """SKILL.md を持たない旧名ディレクトリは無関係とみなして温存する"""
        unrelated = tmp_path / ".claude/skills/nano-banana-pro"
        unrelated.mkdir(parents=True)
        (unrelated / "keep.txt").write_text("unrelated")

        proc = _run_install(tmp_path)
        assert proc.returncode == 0
        assert (unrelated / "keep.txt").exists()


class TestDispatcher:
    def test_version_exits_zero(self, installed_home):
        proc = _run_dispatcher(installed_home, "version")
        assert proc.returncode == 0
        assert "ccskill-nanobanana" in proc.stdout

    def test_help_lists_subcommands(self, installed_home):
        proc = _run_dispatcher(installed_home, "help")
        assert proc.returncode == 0
        for sub in ("generate", "browse", "doctor", "uninstall", "version", "help"):
            assert sub in proc.stdout

    def test_no_args_shows_help(self, installed_home):
        proc = _run_dispatcher(installed_home)
        assert proc.returncode == 0
        assert "generate" in proc.stdout

    def test_unknown_command_fails(self, installed_home):
        proc = _run_dispatcher(installed_home, "nosuchcommand")
        assert proc.returncode != 0

    def test_generate_wires_to_python_validation(self, installed_home, tmp_path):
        """別ディレクトリから generate がスクリプト本体まで届くこと。
        lite に 2K 指定は API 呼び出し前に失敗して返る(課金なし)"""
        workdir = tmp_path / "elsewhere"
        workdir.mkdir(parents=True, exist_ok=True)
        proc = _run_dispatcher(
            installed_home, "generate", "test prompt", "--resolution", "2K",
            cwd=workdir,
        )
        assert proc.returncode != 0
        assert "1K" in proc.stdout

    def test_generate_help_passthrough(self, installed_home):
        proc = _run_dispatcher(installed_home, "generate", "--help")
        assert proc.returncode == 0
        assert "--model" in proc.stdout


class TestBrowseSync:
    def test_browse_sync_only_deploys_webapp(self, installed_home):
        """browse --sync-only でギャラリーへWebアプリ一式が配備される"""
        proc = _run_dispatcher(installed_home, "browse", "--sync-only")
        assert proc.returncode == 0, f"stdout:\n{proc.stdout}\nstderr:\n{proc.stderr}"
        gallery = installed_home / ".ccskill-nanobanana/gallery"
        assert (gallery / "index.html").is_file()
        assert (gallery / "app.css").is_file()
        assert (gallery / "app.js").is_file()
        assert (gallery / "index.json").is_file()
        assert (gallery / "images").is_dir()

    def test_browse_sync_keeps_existing_index(self, installed_home):
        """既存の index.json は上書きされない"""
        gallery = installed_home / ".ccskill-nanobanana/gallery"
        gallery.mkdir(parents=True)
        (gallery / "index.json").write_text('{"entries": [{"prompt": "existing"}]}')

        proc = _run_dispatcher(installed_home, "browse", "--sync-only")
        assert proc.returncode == 0
        assert "existing" in (gallery / "index.json").read_text()


class TestDoctor:
    def test_doctor_runs(self, installed_home):
        """doctor が実行でき、環境情報を表示する"""
        proc = _run_dispatcher(installed_home, "doctor")
        # リポジトリに .env があれば exit 0、なくても診断自体は出力される
        assert "Environment" in proc.stdout
        assert "GEMINI_API_KEY" in proc.stdout

    def test_doctor_does_not_leak_secrets(self, installed_home):
        """doctor の出力に APIキーの値が含まれない"""
        proc = _run_dispatcher(installed_home, "doctor")
        env_file = REPO_DIR / ".env"
        if env_file.exists():
            for line in env_file.read_text().splitlines():
                if "=" in line and not line.strip().startswith("#"):
                    value = line.split("=", 1)[1].strip()
                    if value:
                        assert value not in proc.stdout
                        assert value not in proc.stderr


class TestUninstall:
    def test_uninstall_removes_symlinks(self, installed_home):
        proc = _run_dispatcher(installed_home, "uninstall")
        assert proc.returncode == 0
        assert not (installed_home / ".local/bin/ccskill-nanobanana").exists()
        assert not (installed_home / ".claude/skills/ccskill-nanobanana").exists()

    def test_uninstall_keeps_repo_intact(self, installed_home):
        _run_dispatcher(installed_home, "uninstall")
        assert DISPATCHER.exists()
        assert (REPO_DIR / ".claude/skills/ccskill-nanobanana/SKILL.md").exists()

    def test_uninstall_keeps_gallery(self, installed_home):
        """アンインストールしてもギャラリーストア(ユーザデータ)は残る"""
        gallery = installed_home / ".ccskill-nanobanana/gallery/images"
        gallery.mkdir(parents=True)
        (gallery / "keep.png").write_bytes(b"data")

        _run_dispatcher(installed_home, "uninstall")
        assert (gallery / "keep.png").exists()
