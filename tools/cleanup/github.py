"""Ask GitHub about branches and pull requests, and delete a branch.

It uses the commands `gh` and `git`, which are on every machine of GitHub.

---
architecture: [ARCH-CLEAN-01]
"""

import json
import subprocess
from typing import Any

from tools.cleanup.rules import Pull, Repository

_PAGE = 100


def read(name: str) -> Repository:
    """Ask GitHub for the branches and pull requests of a repository."""
    # Branches first: a pull request that opens in between then still keeps its branch.
    branches = _pages(f"repos/{name}/branches?")
    pulls = _pages(f"repos/{name}/pulls?state=all&")
    return Repository(
        main=_ask(f"repos/{name}")["default_branch"],
        branches={branch["name"]: branch["commit"]["sha"] for branch in branches},
        pulls=[_pull(pull, name) for pull in pulls],
    )


def _pull(answer: dict[str, Any], repository: str) -> Pull:
    head = answer["head"]
    return Pull(
        number=answer["number"],
        open=answer["state"] == "open",
        merged=bool(answer["merged_at"]),
        head=head["ref"],
        commit=head["sha"],
        base=answer["base"]["ref"],
        own=bool(head["repo"]) and head["repo"]["full_name"] == repository,
    )


def _pages(address: str) -> list[dict[str, Any]]:
    found: list[dict[str, Any]] = []
    while True:
        number = len(found) // _PAGE + 1
        page = _ask(f"{address}per_page={_PAGE}&page={number}")
        found += page
        if len(page) < _PAGE:
            return found


def _ask(address: str) -> Any:
    return json.loads(_run("gh", "api", address))


def delete(remote: str, name: str, commit: str) -> None:
    """Delete a branch, but only when commit is still its last one."""
    branch = f"refs/heads/{name}"
    lease = f"--force-with-lease={branch}:{commit}"
    _run("git", "push", "-q", lease, remote, f":{branch}")


def _run(*command: str) -> str:
    done = subprocess.run(command, capture_output=True, text=True, check=False)
    if done.returncode:
        raise RuntimeError(f"{command[0]} {command[1]}: {done.stderr.strip()}")
    return done.stdout
