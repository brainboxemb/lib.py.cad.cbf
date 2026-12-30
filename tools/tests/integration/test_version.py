"""Git gives CBF its version, in a clone and in an archive from GitHub.

---
architecture: [ARCH-VERSION-01]
"""

import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[3]
FILES = ("pyproject.toml", ".git_archival.txt", ".gitattributes")


def git(folder: Path, *arguments: str) -> str:
    who = ("-c", "user.name=test", "-c", "user.email=test@example.com")
    command = ["git", *who, *arguments]
    done = subprocess.run(
        command, cwd=folder, capture_output=True, text=True, check=True
    )
    return done.stdout.strip()


def version(folder: Path) -> str:
    command = [sys.executable, "-m", "hatchling", "version"]
    done = subprocess.run(
        command, cwd=folder, capture_output=True, text=True, check=True
    )
    return done.stdout.strip()


@pytest.fixture
def released(tmp_path):
    """A small repository with the version settings of CBF and the tag v0.1.0."""
    folder = tmp_path / "repository"
    folder.mkdir()
    for name in FILES:
        shutil.copy(ROOT / name, folder)
    git(folder, "init", "--quiet", "--initial-branch=main")
    git(folder, "add", ".")
    git(folder, "commit", "--quiet", "--message=first")
    git(folder, "tag", "v0.1.0")
    return folder


def test_a_tag_is_the_release(released):
    """Asks the version of a release.

    ---
    given: a repository of which the last commit has the tag v0.1.0
    expect: version 0.1.0
    """
    assert version(released) == "0.1.0"


def test_every_merge_after_it_counts(released, tmp_path):
    """Asks the version of a snapshot, also in an archive, which has no Git.

    ---
    given: two commits after the tag v0.1.0
    expect: version 0.2.0.dev2 with the last commit, from Git and in an archive
    """
    for name in ("second", "third"):
        git(released, "commit", "--quiet", "--allow-empty", f"--message={name}")
    commit = git(released, "rev-parse", "HEAD")
    git(released, "archive", "--output=../cbf.tar", "HEAD")
    unpacked = tmp_path / "unpacked"
    with tarfile.open(tmp_path / "cbf.tar") as archive:
        archive.extractall(unpacked, filter="data")

    for folder in (released, unpacked):
        number, _, name = version(folder).partition("+g")
        assert number == "0.2.0.dev2"
        assert name and commit.startswith(name)
