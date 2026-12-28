"""GitBranches works on a real repository, here in a temporary folder.

---
rules: [OUT-01]
architecture: [ARCH-OUT-01]
"""

import subprocess

import pytest

from tools.output.__main__ import main
from tools.output.branches import GitBranches


def git(folder, *arguments):
    command = ["git", "-c", "user.name=t", "-c", "user.email=t@example.com"]
    result = subprocess.run(
        [*command, *arguments], cwd=folder, check=True, capture_output=True, text=True
    )
    return result.stdout.strip()


@pytest.fixture
def clone(tmp_path):
    git(tmp_path, "init", "-q", "--bare", "remote.git")
    git(tmp_path, "clone", "-q", "remote.git", "clone")
    folder = tmp_path / "clone"
    (folder / "source.py").write_text("source", encoding="utf-8")
    git(folder, "add", ".")
    git(folder, "commit", "-q", "-m", "source")
    git(folder, "push", "-q", "origin", "HEAD:refs/heads/main")
    return folder


def test_a_written_branch_has_only_its_files_and_one_commit(clone):
    """Test: write the same branch twice, with other files the second time.
    Expect: only the second files, byte for byte, and one commit.
    """
    branches = GitBranches(clone)
    files = {"index.html": b"<p>\xc3\xa9", "pr-1/picture.png": b"\x89PNG\r\n\x00"}

    branches.write("build/pr-1", {"old.html": b""}, "first")
    branches.write("build/pr-1", files, "second")

    assert branches.read("build/pr-1") == files
    git(clone, "fetch", "-q", "origin", "build/pr-1")
    assert git(clone, "rev-list", "--count", "FETCH_HEAD") == "1"


def test_writing_leaves_the_checkout_alone(clone):
    """Test: write a branch from a normal checkout.
    Expect: the checkout has no changes and is still on the same commit.
    """
    before = git(clone, "rev-parse", "HEAD")

    GitBranches(clone).write("build/main", {"index.html": b""}, "output")

    assert git(clone, "status", "--porcelain") == ""
    assert git(clone, "rev-parse", "HEAD") == before


def test_names_are_only_the_branches_with_the_prefix(clone):
    """Test: ask for the build/ branches, before and after writing one.
    Expect: first none, then only the written branch, and never main.
    """
    branches = GitBranches(clone)
    assert branches.names("build/") == []

    branches.write("build/pr-1", {"a": b""}, "output")

    assert branches.names("build/") == ["build/pr-1"]


def test_a_problem_with_git_is_reported(clone, capsys):
    """Test: publish while the remote repository does not exist.
    Expect: code 1 and a message with the Git command that failed.
    """
    git(clone, "remote", "set-url", "origin", "missing.git")

    assert main(["publish"], GitBranches(clone)) == 1
    assert "git ls-remote" in capsys.readouterr().err
