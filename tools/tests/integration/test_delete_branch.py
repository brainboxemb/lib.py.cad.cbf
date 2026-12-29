"""Deleting a branch works on a real repository, here in a temporary folder.

---
architecture: [ARCH-CLEAN-01]
"""

import subprocess

import pytest

from tools.cleanup.github import delete


def git(folder, *arguments):
    command = ["git", "-c", "user.name=t", "-c", "user.email=t@example.com"]
    result = subprocess.run(
        [*command, *arguments], cwd=folder, check=True, capture_output=True, text=True
    )
    return result.stdout.strip()


@pytest.fixture
def remote(tmp_path):
    git(tmp_path, "init", "-q", "--bare", "remote.git")
    folder = tmp_path / "remote.git"
    tree = git(folder, "hash-object", "-w", "-t", "tree", "/dev/null")
    for name in ("main", "7-ring"):
        commit = git(folder, "commit-tree", tree, "-m", name)
        git(folder, "update-ref", f"refs/heads/{name}", commit)
    return folder


def branches(remote):
    return git(remote, "branch", "--format=%(refname:short)").splitlines()


def test_only_the_named_branch_is_deleted(remote):
    """Checks that Git removes the branch, and leaves the others alone.

    ---
    given: a repository with two branches; delete one with its last commit.
    expect: only the other one is left.
    """
    delete(str(remote), "7-ring", git(remote, "rev-parse", "7-ring"))

    assert branches(remote) == ["main"]


def test_a_branch_with_a_newer_commit_is_not_deleted(remote):
    """Checks that a push just before the deletion is not lost.

    ---
    given: delete a branch while its last commit is another one than we read before.
    expect: Git refuses it, and the branch is still there.
    """
    with pytest.raises(RuntimeError, match="stale info"):
        delete(str(remote), "7-ring", git(remote, "rev-parse", "main"))

    assert "7-ring" in branches(remote)
