"""install.sh とディスパッチャ ccskill-nanobanana のテスト (issue 011)

HOME を一時ディレクトリに差し替えて実行するため、実環境の
~/.local/bin / ~/.claude/skills / ~/.ccskill-nanobanana には触れない。
pip install は CCSKILL_NANOBANANA_INSTALL_SKIP_DEPS=1 でスキップする。

install.sh は自分の置き場所をリポジトリとみなし、3.11 未満の venv を削除して作り直す。
実リポジトリの venv を作り直さないよう、すべてのテストは install.sh などを複製した
疑似リポジトリで実行する(_make_fake_repo)。疑似リポジトリの venv は既定で実リポジトリの
venv へのシンボリックリンクにする。install.sh の削除は `rm -rf "$VENV_DIR"`(末尾に / なし)
なので、リンクが不合格と判定されても消えるのはリンク自体で、リンク先は消えない
(TestRealVenvProtection で確かめる)。
"""

import os
import re
import subprocess
from pathlib import Path

import pytest

REPO_DIR = Path(__file__).parent.parent
REAL_VENV = REPO_DIR / "venv"
# 疑似リポジトリの .env に書くダミーのキー。doctor がこの値を出力しないことを確かめる
DUMMY_SECRET = "dummy-secret-value-for-test-0123456789"
RECREATE_MESSAGE = "Existing venv does not use Python 3.11+; recreating it"

_ANSI = re.compile(r"\x1b\[[0-9;]*m")


def _plain_lines(text: str) -> list[str]:
    """色付けの制御文字を除いた行の一覧"""
    return [_ANSI.sub("", line).strip() for line in text.splitlines()]


def _env(home: Path) -> dict:
    env = dict(os.environ)
    # generate_image の import 時に実リポジトリの .env が環境変数に読み込まれていることがある。
    # 本物のキーを子プロセスに渡さず、疑似リポジトリの .env(ダミー)で判定させる
    env.pop("GEMINI_API_KEY", None)
    env.pop("GOOGLE_API_KEY", None)  # SDK はこちらも読む
    env["HOME"] = str(home)
    env["CCSKILL_NANOBANANA_INSTALL_SKIP_DEPS"] = "1"
    # ギャラリーストアも一時 HOME 配下に隔離
    env["CCSKILL_NANOBANANA_GALLERY_DIR"] = str(home / ".ccskill-nanobanana/gallery")
    return env


def _make_fake_repo(tmp_path: Path, venv: str | Path = "link") -> Path:
    """install.sh・ディスパッチャ・generate_image.py を複製した疑似リポジトリを作る。

    venv:
      "link" … 実リポジトリの venv へのシンボリックリンク(ディスパッチャの generate 用)
      "old"  … どのバージョン判定にも失敗する python を置いた venv(3.11 未満を模す)
      "none" … venv を置かない(テスト側で組み立てる)
      Path   … 指定したディレクトリへのシンボリックリンク
    """
    repo = tmp_path / "fake_repo"
    skill_dir = repo / ".claude/skills/ccskill-nanobanana"
    skill_dir.mkdir(parents=True)
    (skill_dir / "SKILL.md").write_text("# skill")
    for name in ("install.sh", "ccskill-nanobanana", "requirements.txt", "generate_image.py"):
        target = repo / name
        target.write_bytes((REPO_DIR / name).read_bytes())
        target.chmod(0o755)
    (repo / ".env").write_text(f"GEMINI_API_KEY={DUMMY_SECRET}\n")

    if venv == "link":
        (repo / "venv").symlink_to(REAL_VENV)
    elif venv == "old":
        bin_dir = repo / "venv/bin"
        bin_dir.mkdir(parents=True)
        stub = bin_dir / "python"
        stub.write_text("#!/bin/bash\nexit 1\n")
        stub.chmod(0o755)
        (repo / "venv/OLD_VENV_MARKER").write_text("old")
    elif isinstance(venv, Path):
        (repo / "venv").symlink_to(venv)
    return repo


def _run_install(home: Path, repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["bash", str(repo / "install.sh"), *args],
        capture_output=True,
        text=True,
        env=_env(home),
        cwd=repo,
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
def repo(tmp_path: Path) -> Path:
    """venv が実リポジトリの venv へのリンクになっている疑似リポジトリ"""
    return _make_fake_repo(tmp_path)


@pytest.fixture
def home(tmp_path: Path) -> Path:
    path = tmp_path / "home"
    path.mkdir()
    return path


@pytest.fixture
def installed_home(home: Path, repo: Path) -> Path:
    """疑似リポジトリの install.sh を実行済みの一時 HOME"""
    proc = _run_install(home, repo)
    assert proc.returncode == 0, f"install.sh failed:\n{proc.stdout}\n{proc.stderr}"
    return home


class TestInstallScript:
    def test_install_exits_zero(self, home, repo):
        proc = _run_install(home, repo)
        assert proc.returncode == 0, f"stdout:\n{proc.stdout}\nstderr:\n{proc.stderr}"

    def test_creates_bin_symlink(self, installed_home, repo):
        link = installed_home / ".local/bin/ccskill-nanobanana"
        assert link.is_symlink()
        assert link.resolve() == (repo / "ccskill-nanobanana").resolve()

    def test_creates_user_skill_symlink(self, installed_home, repo):
        link = installed_home / ".claude/skills/ccskill-nanobanana"
        assert link.is_symlink()
        # symlink 経由で SKILL.md が解決できる(= Claude Code が認識できる)
        assert (link / "SKILL.md").is_file()
        assert link.resolve() == (repo / ".claude/skills/ccskill-nanobanana").resolve()

    def test_idempotent_rerun(self, installed_home, repo):
        proc = _run_install(installed_home, repo)
        assert proc.returncode == 0, f"stdout:\n{proc.stdout}\nstderr:\n{proc.stderr}"
        assert (installed_home / ".local/bin/ccskill-nanobanana").is_symlink()
        assert (installed_home / ".claude/skills/ccskill-nanobanana").is_symlink()

    def test_refuses_foreign_skill_dir(self, home, repo):
        """SKILL.md を持たない実体ディレクトリが既にある場合は壊さずエラー"""
        foreign = home / ".claude/skills/ccskill-nanobanana"
        foreign.mkdir(parents=True)
        (foreign / "keep.txt").write_text("do not delete")
        proc = _run_install(home, repo)
        assert proc.returncode != 0
        assert (foreign / "keep.txt").exists()

    def test_replaces_stale_skill_copy(self, home, repo):
        """SKILL.md を持つ実体ディレクトリ(過去の手動コピー)は symlink に置換する"""
        stale = home / ".claude/skills/ccskill-nanobanana"
        stale.mkdir(parents=True)
        (stale / "SKILL.md").write_text("# old copy")
        proc = _run_install(home, repo)
        assert proc.returncode == 0, f"stdout:\n{proc.stdout}\nstderr:\n{proc.stderr}"
        assert (home / ".claude/skills/ccskill-nanobanana").is_symlink()


class TestMigrationFromV1:
    """旧バージョン (nano-banana-pro) からのマイグレーションテスト"""

    def test_old_skill_symlink_replaced(self, home, repo, tmp_path):
        """旧スキル名の symlink は削除され、新名称で登録される"""
        old_target = tmp_path / "somewhere/nano-banana-pro"
        old_target.mkdir(parents=True)
        (old_target / "SKILL.md").write_text("# old skill")
        old_link = home / ".claude/skills/nano-banana-pro"
        old_link.parent.mkdir(parents=True)
        old_link.symlink_to(old_target)

        proc = _run_install(home, repo)
        assert proc.returncode == 0, f"stdout:\n{proc.stdout}\nstderr:\n{proc.stderr}"
        assert not old_link.exists()
        assert (home / ".claude/skills/ccskill-nanobanana").is_symlink()

    def test_old_skill_copy_replaced(self, home, repo):
        """旧スキル名の実体コピー(SKILL.md あり)も削除される"""
        old_copy = home / ".claude/skills/nano-banana-pro"
        old_copy.mkdir(parents=True)
        (old_copy / "SKILL.md").write_text("# old copy")

        proc = _run_install(home, repo)
        assert proc.returncode == 0
        assert not old_copy.exists()

    def test_unrelated_old_name_dir_kept(self, home, repo):
        """SKILL.md を持たない旧名ディレクトリは無関係とみなして温存する"""
        unrelated = home / ".claude/skills/nano-banana-pro"
        unrelated.mkdir(parents=True)
        (unrelated / "keep.txt").write_text("unrelated")

        proc = _run_install(home, repo)
        assert proc.returncode == 0
        assert (unrelated / "keep.txt").exists()


class TestRealVenvProtection:
    """疑似リポジトリの venv をリンクにしても、リンク先の venv は消えない"""

    def test_invalid_linked_venv_removes_only_the_link(self, tmp_path, home):
        """リンク先が不合格の venv でも、install.sh が消すのはリンクだけで、
        新しい venv は疑似リポジトリ側に作られる"""
        target = tmp_path / "linked_venv"
        (target / "bin").mkdir(parents=True)
        stub = target / "bin/python"
        stub.write_text("#!/bin/bash\nexit 1\n")
        stub.chmod(0o755)
        (target / "KEEP").write_text("must survive")
        repo = _make_fake_repo(tmp_path, venv=target)

        proc = _run_install(home, repo)

        assert proc.returncode == 0, f"stdout:\n{proc.stdout}\nstderr:\n{proc.stderr}"
        assert RECREATE_MESSAGE in _plain_lines(proc.stdout)
        assert (target / "KEEP").read_text() == "must survive"
        assert stub.exists()
        assert not (repo / "venv").is_symlink()
        assert (repo / "venv/bin/python").exists()

    def test_valid_linked_venv_is_reused(self, home, repo):
        """リンク先が有効な venv なら作り直さずに使う(実リポジトリの venv を変更しない)"""
        proc = _run_install(home, repo)
        assert proc.returncode == 0
        assert RECREATE_MESSAGE not in _plain_lines(proc.stdout)
        assert (repo / "venv").is_symlink()
        assert (repo / "venv").resolve() == REAL_VENV.resolve()


class TestPythonRequirement:
    """google-genai 3.8.0 以上は Python 3.11 以上が必要 (issue 035)"""

    def test_requirements_pin_genai_3_8(self):
        """requirements.txt が google-genai 3.8.0 以上を要求する"""
        lines = (REPO_DIR / "requirements.txt").read_text().splitlines()
        assert "google-genai>=3.8.0" in lines

    def test_old_venv_is_recreated(self, tmp_path, home):
        """3.11 未満の既存 venv は作り直される"""
        repo = _make_fake_repo(tmp_path, venv="old")
        proc = _run_install(home, repo)
        assert proc.returncode == 0, f"stdout:\n{proc.stdout}\nstderr:\n{proc.stderr}"
        assert not (repo / "venv/OLD_VENV_MARKER").exists()
        check = subprocess.run(
            [str(repo / "venv/bin/python"), "-c",
             "import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)"],
            capture_output=True,
        )
        assert check.returncode == 0, "作り直した venv の Python が 3.11 未満"
        assert RECREATE_MESSAGE in _plain_lines(proc.stdout)

    def test_doctor_requires_3_11(self, tmp_path, home):
        """doctor は 3.11 未満の venv を不合格として 3.11 を案内する"""
        repo = _make_fake_repo(tmp_path, venv="old")
        proc = subprocess.run(
            [str(repo / "ccskill-nanobanana"), "doctor"],
            capture_output=True, text=True, env=_env(home), cwd=repo, timeout=120,
        )
        assert proc.returncode != 0
        assert ">= 3.11" in proc.stdout


class TestDoctorGenaiVersion:
    """doctor は google-genai 3.8.0 以上であることも確かめる (レビュー指摘 5)"""

    @staticmethod
    def _repo_with_genai_version(tmp_path: Path, version: str) -> Path:
        """実リポジトリの Python を使い、google.genai だけを指定バージョンの偽物に差し替えた venv"""
        repo = _make_fake_repo(tmp_path, venv="none")
        fake_site = tmp_path / "fake_site"
        (fake_site / "google/genai").mkdir(parents=True)
        (fake_site / "google/genai/__init__.py").write_text(f'__version__ = "{version}"\n')
        bin_dir = repo / "venv/bin"
        bin_dir.mkdir(parents=True)
        wrapper = bin_dir / "python"
        wrapper.write_text(
            "#!/bin/bash\n"
            f'PYTHONPATH="{fake_site}${{PYTHONPATH:+:$PYTHONPATH}}" '
            f'exec "{REAL_VENV / "bin/python"}" "$@"\n'
        )
        wrapper.chmod(0o755)
        return repo

    def _doctor(self, repo: Path, home: Path) -> subprocess.CompletedProcess:
        return subprocess.run(
            [str(repo / "ccskill-nanobanana"), "doctor"],
            capture_output=True, text=True, env=_env(home), cwd=repo, timeout=120,
        )

    def test_old_genai_fails_with_install_guidance(self, tmp_path, home):
        repo = self._repo_with_genai_version(tmp_path, "1.52.0")

        proc = self._doctor(repo, home)

        assert proc.returncode != 0
        [line] = [l for l in _plain_lines(proc.stdout) if "google-genai" in l and "✗" in l]
        assert "1.52.0" in line and ">= 3.8.0" in line and "./install.sh" in line

    def test_new_genai_passes(self, tmp_path, home):
        repo = self._repo_with_genai_version(tmp_path, "3.8.0")

        proc = self._doctor(repo, home)

        [line] = [l for l in _plain_lines(proc.stdout) if "google-genai" in l and "✓" in l
                  and "Dependencies" not in l]
        assert "3.8.0" in line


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
        lite に 2K 指定は API 呼び出し前に失敗して返る(課金なし)。
        既定モデル(nb3)は 2K を受け付けるため、--model lite を必ず明示する"""
        workdir = tmp_path / "elsewhere"
        workdir.mkdir(parents=True, exist_ok=True)
        proc = _run_dispatcher(
            installed_home, "generate", "test prompt", "--model", "lite", "--resolution", "2K",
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
        assert "Environment" in proc.stdout
        assert "GEMINI_API_KEY" in proc.stdout

    def test_doctor_does_not_leak_secrets(self, installed_home):
        """doctor の出力に .env のキーの値が含まれない(疑似リポジトリのダミー値で確かめる)"""
        proc = _run_dispatcher(installed_home, "doctor")
        assert ".env present" in proc.stdout
        assert DUMMY_SECRET not in proc.stdout
        assert DUMMY_SECRET not in proc.stderr


class TestUninstall:
    def test_uninstall_removes_symlinks(self, installed_home):
        proc = _run_dispatcher(installed_home, "uninstall")
        assert proc.returncode == 0
        assert not (installed_home / ".local/bin/ccskill-nanobanana").exists()
        assert not (installed_home / ".claude/skills/ccskill-nanobanana").exists()

    def test_uninstall_keeps_repo_intact(self, installed_home, repo):
        _run_dispatcher(installed_home, "uninstall")
        assert (repo / "ccskill-nanobanana").exists()
        assert (repo / ".claude/skills/ccskill-nanobanana/SKILL.md").exists()

    def test_uninstall_keeps_gallery(self, installed_home):
        """アンインストールしてもギャラリーストア(ユーザデータ)は残る"""
        gallery = installed_home / ".ccskill-nanobanana/gallery/images"
        gallery.mkdir(parents=True)
        (gallery / "keep.png").write_bytes(b"data")

        _run_dispatcher(installed_home, "uninstall")
        assert (gallery / "keep.png").exists()
