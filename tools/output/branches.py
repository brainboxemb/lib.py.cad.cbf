"""Branches that hold generated files instead of source code.

---
architecture: [ARCH-OUT-01]
"""

import os
import subprocess
import tempfile
from pathlib import Path
from typing import Protocol

type Files = dict[str, bytes]

_AUTHOR = {
    f"GIT_{role}_{key}": value
    for role in ("AUTHOR", "COMMITTER")
    for key, value in {
        "NAME": "github-actions[bot]",
        "EMAIL": "41898282+github-actions[bot]@users.noreply.github.com",
    }.items()
}


class Branches(Protocol):
    """What the output tasks need from Git. Tests use one in memory."""

    def names(self, prefix: str) -> list[str]:
        """Return the names of the remote branches that start with prefix."""

    def read(self, name: str) -> Files:
        """Return every file on a remote branch."""

    def write(self, name: str, files: Files, message: str) -> None:
        """Replace a remote branch by one commit that has only these files."""


class GitBranches:
    """Branches on the remote of a local clone. The checkout is never touched."""

    def __init__(self, clone: Path, remote: str = "origin") -> None:
        self._clone = clone
        self._remote = remote

    def names(self, prefix: str) -> list[str]:
        pattern = f"refs/heads/{prefix}*"
        lines = self._git("ls-remote", self._remote, pattern).decode().splitlines()
        return [line.split("refs/heads/", 1)[1] for line in lines]

    def read(self, name: str) -> Files:
        self._git("fetch", "-q", "--depth=1", self._remote, f"refs/heads/{name}")
        commit = self._git("rev-parse", "FETCH_HEAD").decode().strip()
        listing = self._git("ls-tree", "-r", "-z", "--name-only", commit).decode()
        paths = [path for path in listing.split("\0") if path]
        return {path: self._git("show", f"{commit}:{path}") for path in paths}

    def write(self, name: str, files: Files, message: str) -> None:
        with tempfile.TemporaryDirectory() as folder:
            index = {"GIT_INDEX_FILE": str(Path(folder, "index"))}
            for path, data in files.items():
                blob = self._git("hash-object", "-w", "--stdin", data=data)
                entry = f"100644,{blob.decode().strip()},{path}"
                self._git("update-index", "--add", "--cacheinfo", entry, env=index)
            tree = self._git("write-tree", env=index).decode().strip()
        commit = self._git("commit-tree", tree, "-m", message, env=_AUTHOR)
        target = f"{commit.decode().strip()}:refs/heads/{name}"
        self._git("push", "-q", "--force", self._remote, target)

    def _git(
        self, *arguments: str, data: bytes = b"", env: dict[str, str] | None = None
    ) -> bytes:
        result = subprocess.run(
            ["git", *arguments],
            cwd=self._clone,
            input=data,
            capture_output=True,
            env={**os.environ, **(env or {})},
        )
        if result.returncode:
            problem = result.stderr.decode(errors="replace").strip()
            raise RuntimeError(f"git {arguments[0]}: {problem}")
        return result.stdout
