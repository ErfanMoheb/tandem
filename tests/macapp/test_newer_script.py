"""app/macos/newer.sh: is there a newer Tandem than the installed app? With repositories made here; no network."""

import os
import shutil
import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[2] / "app/macos/newer.sh"
pytestmark = pytest.mark.skipif(not shutil.which("git") or not shutil.which("bash"), reason="needs git and bash")


class Place:
    """An origin, the checkout on this Mac, and a pretend installed app that knows its commit."""

    def __init__(self, tmp: Path) -> None:
        self.origin, self.here, self.app = tmp / "origin", tmp / "here", tmp / "Tandem.app"
        shims = tmp / "bin"
        for d in (self.origin, self.app, shims):
            d.mkdir()
        (shims / "defaults").write_text('#!/bin/sh\ncat "${2%/Contents/Info}/commit"\n')  # what macOS reads from Info.plist
        (shims / "defaults").chmod(0o755)
        who = {f"GIT_{a}_{b}": "tests@example.com" for a in ("AUTHOR", "COMMITTER") for b in ("NAME", "EMAIL")}
        self.env = {**os.environ, **who, "PATH": f"{shims}:{os.environ['PATH']}", "APP": str(self.app),
                    "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull}
        self.git(self.origin, "init", "-q", "-b", "master")
        (self.origin / "app/macos").mkdir(parents=True)
        shutil.copy(SCRIPT, self.origin / "app/macos/newer.sh")
        self.release("0.1.0")
        self.git(tmp, "clone", "-q", str(self.origin), str(self.here))
        self.install()

    def git(self, where: Path, *args: str) -> str:
        return subprocess.run(["git", "-C", str(where), *args], env=self.env, check=True, capture_output=True, text=True).stdout.strip()

    def commit(self, where: Path, name: str, text: str) -> None:
        (where / name).parent.mkdir(parents=True, exist_ok=True)
        (where / name).write_text(text)
        self.git(where, "add", "-A")
        self.git(where, "commit", "-q", "-m", name)

    def release(self, version: str) -> None:
        self.commit(self.origin, "pyproject.toml", f'[project]\nversion = "{version}"\n')

    def install(self) -> None:
        (self.app / "commit").write_text(self.git(self.here, "rev-parse", "HEAD"))

    def look(self) -> tuple[int, str]:
        run = subprocess.run(["bash", str(self.here / "app/macos/newer.sh")], env=self.env, capture_output=True, text=True, timeout=60, check=False)
        return run.returncode, run.stdout.strip()


@pytest.fixture
def place(tmp_path: Path) -> Place:
    return Place(tmp_path)


def test_nothing_newer(place: Place) -> None:
    assert place.look() == (0, "")


def test_a_newer_one_is_named_and_nothing_is_changed(place: Place) -> None:
    before = place.git(place.here, "rev-parse", "HEAD")
    place.release("0.2.0")
    assert place.look() == (10, "0.2.0")
    assert place.git(place.here, "rev-parse", "HEAD") == before
    assert place.git(place.here, "status", "--porcelain") == ""


def test_a_change_without_a_new_number_counts(place: Place) -> None:
    place.commit(place.origin, "tandem/brain.py", "x = 1\n")
    assert place.look() == (10, "0.1.0")


def test_notes_and_tests_do_not(place: Place) -> None:
    for name in ("README.md", "app/macos/README.md", "tests/test_x.py", "docs/notes/x.md"):
        place.commit(place.origin, name, "x\n")
    assert place.look() == (0, "")


def test_the_checkout_is_new_but_the_app_is_not(place: Place) -> None:
    """After an update that failed half way, or a commit made on this Mac."""
    place.release("0.2.0")
    place.git(place.here, "pull", "-q", "--ff-only")
    assert place.look() == (10, "0.2.0")
    place.install()
    assert place.look() == (0, "")


def test_not_offered_when_update_would_refuse(place: Place) -> None:
    place.release("0.2.0")
    (place.here / "pyproject.toml").write_text("mine\n")
    assert place.look() == (0, "")
    place.git(place.here, "checkout", "-q", "pyproject.toml")
    place.commit(place.here, "tandem/mine.py", "x = 1\n")  # the two have gone different ways
    assert place.look() == (0, "")


def test_this_mac_is_ahead(place: Place) -> None:
    place.commit(place.here, "tandem/mine.py", "x = 1\n")
    place.install()
    assert place.look() == (0, "")


def test_no_answer_is_no_news(place: Place) -> None:
    place.release("0.2.0")
    place.origin.rename(place.origin.with_name("gone"))
    code, said = place.look()
    assert code not in (0, 10) and said == ""


def test_an_app_that_does_not_know_its_commit(place: Place) -> None:
    (place.app / "commit").unlink()
    assert place.look() == (0, "")
    place.release("0.2.0")
    assert place.look() == (10, "0.2.0")
