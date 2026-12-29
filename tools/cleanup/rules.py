"""Which branches are finished, and the report about them.

---
architecture: [ARCH-CLEAN-01]
"""

import re
from collections.abc import Callable
from dataclasses import dataclass

_OUTPUT = re.compile(r"build/pr-([1-9][0-9]*)")


@dataclass(frozen=True)
class Pull:
    """What we need to know of a pull request."""

    number: int
    open: bool
    merged: bool
    head: str
    commit: str
    base: str
    own: bool
    """The branch is in this repository, not in a copy of somebody else."""


@dataclass(frozen=True)
class Repository:
    """The branches with their last commit, and all pull requests."""

    main: str
    branches: dict[str, str]
    pulls: list[Pull]


def finished(repository: Repository) -> dict[str, Pull]:
    """Return the branches that may go, each with the pull request that says so."""
    found = {}
    for name, commit in repository.branches.items():
        if _always_stays(name, repository):
            continue
        for pull in repository.pulls:
            if _is_merged(name, commit, pull, repository.main) or _is_old_output(
                name, pull
            ):
                found[name] = pull
                break
    return found


def unclear(repository: Repository) -> list[str]:
    """Return the branches that a person must judge."""
    done = finished(repository)
    return [
        name
        for name in repository.branches
        if name not in done and not _always_stays(name, repository)
    ]


def _always_stays(name: str, repository: Repository) -> bool:
    if name in (repository.main, "gh-pages"):
        return True
    if name.startswith("build/") and not _OUTPUT.fullmatch(name):
        return True
    return any(
        pull.open and name in (pull.head, pull.base) for pull in repository.pulls
    )


def _is_merged(name: str, commit: str, pull: Pull, main: str) -> bool:
    """A squash leaves no trace of the branch in main, so compare the last commit."""
    return (
        pull.merged
        and pull.own
        and pull.base == main
        and (pull.head, pull.commit) == (name, commit)
    )


def _is_old_output(name: str, pull: Pull) -> bool:
    output = _OUTPUT.fullmatch(name)
    return bool(output) and int(output[1]) == pull.number and not pull.open


def clean(
    repository: Repository,
    number: int | None,
    remove: Callable[[str, str], None] | None,
) -> tuple[str, bool]:
    """Remove the finished branches, or only those of one pull request.

    Without remove, only say what would go. Returns the report, and if all went well.
    """
    done = finished(repository)
    if number:
        done = {name: pull for name, pull in done.items() if pull.number == number}
    failed = {}
    for name in done if remove else ():
        try:
            remove(name, repository.branches[name])
        except RuntimeError as error:
            failed[name] = str(error).replace("\n", " ")
    text = _report(done, failed, deleted=bool(remove))
    rest = [] if number else unclear(repository)
    if rest:
        text += f"\n## Look at these yourself: {len(rest)}\n\n"
        text += "".join(f"- `{name}`\n" for name in rest)
    return text, not failed


def _report(done: dict[str, Pull], failed: dict[str, str], deleted: bool) -> str:
    """Return what happened, or would happen, as Markdown."""
    if not done:
        return "No branches to remove.\n"
    title = "Removed branches" if deleted else "Would remove these branches"
    lines = [f"## {title}: {len(done) - len(failed)}", ""]
    lines += [
        f"- `{name}`, {'merged' if pull.merged else 'closed'} in #{pull.number}"
        for name, pull in done.items()
        if name not in failed
    ]
    if failed:
        lines += ["", f"## Not removed: {len(failed)}", ""]
        lines += [f"- `{name}`: {problem}" for name, problem in failed.items()]
    return "\n".join(lines) + "\n"
