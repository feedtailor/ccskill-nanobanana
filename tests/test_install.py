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


def _run_dispatcher(
    home: Path,
    *args: str,
    cwd: Path | None = None,
    env_overrides: dict | None = None,
) -> subprocess.CompletedProcess:
    """インストール済み symlink 経由でディスパッチャを実行する"""
    link = home / ".local/bin/ccskill-nanobanana"
    env = _env(home)
    if env_overrides:
        env.update(env_overrides)
    return subprocess.run(
        [str(link), *args],
        capture_output=True,
        text=True,
        env=env,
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


def _make_fake_repo(tmp_path: Path, old_venv: bool) -> Path:
    """install.sh とディスパッチャを複製した疑似リポジトリを作る。
    実リポジトリの venv に触れずに venv の作り直しを検証するため。
    old_venv=True なら、バージョン判定に失敗する(= 3.11 未満を模した)venv を置く"""
    repo = tmp_path / "fake_repo"
    skill_dir = repo / ".claude/skills/ccskill-nanobanana"
    skill_dir.mkdir(parents=True)
    (skill_dir / "SKILL.md").write_text("# skill")
    for name in ("install.sh", "ccskill-nanobanana", "requirements.txt"):
        target = repo / name
        target.write_bytes((REPO_DIR / name).read_bytes())
        target.chmod(0o755)
    if old_venv:
        bin_dir = repo / "venv/bin"
        bin_dir.mkdir(parents=True)
        stub = bin_dir / "python"
        # どのバージョン判定にも失敗する python(= 古い venv)
        stub.write_text("#!/bin/bash\nexit 1\n")
        stub.chmod(0o755)
        (repo / "venv/OLD_VENV_MARKER").write_text("old")
    return repo


class TestPythonRequirement:
    """google-genai 3.8.0 以上は Python 3.11 以上が必要 (issue 035)"""

    def test_requirements_pin_genai_3_8(self):
        """requirements.txt が google-genai 3.8.0 以上を要求する"""
        lines = (REPO_DIR / "requirements.txt").read_text().splitlines()
        assert "google-genai>=3.8.0" in lines

    def test_old_venv_is_recreated(self, tmp_path):
        """3.11 未満の既存 venv は作り直される"""
        repo = _make_fake_repo(tmp_path, old_venv=True)
        home = tmp_path / "home"
        home.mkdir()
        proc = subprocess.run(
            ["bash", str(repo / "install.sh")],
            capture_output=True, text=True, env=_env(home), cwd=repo, timeout=120,
        )
        assert proc.returncode == 0, f"stdout:\n{proc.stdout}\nstderr:\n{proc.stderr}"
        assert not (repo / "venv/OLD_VENV_MARKER").exists()
        check = subprocess.run(
            [str(repo / "venv/bin/python"), "-c",
             "import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)"],
            capture_output=True,
        )
        assert check.returncode == 0, "作り直した venv の Python が 3.11 未満"
        assert "3.11" in proc.stdout

    def test_doctor_requires_3_11(self, tmp_path):
        """doctor は 3.11 未満の venv を不合格として 3.11 を案内する"""
        repo = _make_fake_repo(tmp_path, old_venv=True)
        home = tmp_path / "home"
        home.mkdir()
        proc = subprocess.run(
            [str(repo / "ccskill-nanobanana"), "doctor"],
            capture_output=True, text=True, env=_env(home), cwd=repo, timeout=120,
        )
        assert proc.returncode != 0
        assert ">= 3.11" in proc.stdout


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


class TestBrowseDelegation:
    """browse は内蔵ビューアを持たず、ccskill-gallery が導入済みなら委譲し、
    未導入なら案内して exit 0 する(issue 013: 内蔵ギャラリー撤去)"""

    @staticmethod
    def _make_stub_gallery(tmp_path: Path) -> tuple[Path, Path]:
        """ccskill-gallery のスタブ実行ファイルを作り、呼び出し引数をログに記録させる"""
        stub_dir = tmp_path / "stub_bin"
        stub_dir.mkdir()
        log_file = tmp_path / "gallery_call.log"
        stub = stub_dir / "ccskill-gallery"
        stub.write_text(f'#!/bin/bash\necho "$@" > "{log_file}"\nexit 0\n')
        stub.chmod(0o755)
        return stub_dir, log_file

    def test_browse_delegates_when_ccskill_gallery_available(self, installed_home, tmp_path):
        stub_dir, log_file = self._make_stub_gallery(tmp_path)
        env_overrides = {"PATH": f"{stub_dir}:{os.environ.get('PATH', '')}"}

        proc = _run_dispatcher(
            installed_home, "browse", "--port", "9000", "--no-open",
            env_overrides=env_overrides,
        )

        assert proc.returncode == 0, f"stdout:\n{proc.stdout}\nstderr:\n{proc.stderr}"
        assert log_file.exists(), "ccskill-gallery が呼び出されていない"
        assert log_file.read_text().strip() == "browse --port 9000 --no-open"

    def test_browse_shows_guidance_when_ccskill_gallery_missing(self, installed_home):
        env_overrides = {"PATH": "/usr/bin:/bin"}

        proc = _run_dispatcher(installed_home, "browse", env_overrides=env_overrides)

        assert proc.returncode == 0, f"stdout:\n{proc.stdout}\nstderr:\n{proc.stderr}"
        assert "ccskill-gallery" in proc.stdout
        assert "github.com" in proc.stdout.lower()
        assert ".ccskill-nanobanana/gallery" in proc.stdout

    def test_no_static_webapp_shipped(self):
        """内蔵ビューア一式(browser/)は撤去済み"""
        assert not (REPO_DIR / "browser").exists()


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
