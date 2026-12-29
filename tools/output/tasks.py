"""The two output tasks: write the output of one test run, and publish everything.

They only meet in the output branches, so each can run without the other.

---
architecture: [ARCH-OUT-01]
"""

import json
import re
import shutil
from pathlib import Path

from tools.gallery.page import Example, html
from tools.output import overview
from tools.output.branches import Branches, Files

PREFIX = "build/"
SITE = "gh-pages"
_TARGET = re.compile(r"main|pr-[1-9][0-9]*")


class OutputError(Exception):
    """The output cannot be written or published."""


def target(pull_request: str) -> str:
    """Return the target for a pull request number, or for main.

    ---
    rules: [OUT-02]
    """
    text = pull_request.strip()
    name = text if text == "main" else f"pr-{text}"
    if not _TARGET.fullmatch(name):
        raise OutputError(f"Give a pull request number or main, not {text!r}.")
    return name


def refuse_links(folder: Path) -> None:
    """Refuse a folder with symbolic links; its files may come from a pull request.

    A link could put a file of the machine that makes the output on the page.

    ---
    rules: [OUT-04]
    architecture: [ARCH-OUT-01]
    """
    for path in folder.rglob("*"):
        if path.is_symlink():
            raise OutputError(f"{path.name} is a symbolic link.")


def make(
    examples: list[Example], name: str, commit: str, run: str, source: str = ""
) -> Files:
    """Return the files for one output branch.

    Links to files start with source and the commit.

    ---
    rules: [OUT-01, OUT-03]
    """
    if source:
        source = f"{source}/{commit}/"
    built = [example for example in examples if example.results]
    if not built:
        raise OutputError("No example was built.")
    about = {
        "target": name,
        "commit": commit,
        "run": run,
        "examples": [example.title for example in built],
        "problems": [f"{e.name}: {text}" for e in built for text in e.problems],
    }
    return {
        "index.html": html(built, f"CBF examples: {name}", source).encode(),
        "about.json": json.dumps(about, indent=1).encode(),
        **{f"{e.name}/{path}": data for e in built for path, data in e.files.items()},
    }


def write(branches: Branches, name: str, files: Files) -> str:
    """Replace the output branch of a target and return its name.

    ---
    rules: [OUT-01]
    architecture: [ARCH-OUT-01]
    """
    if not _TARGET.fullmatch(name):
        raise OutputError(f"{name!r} is not a target.")
    if "index.html" not in files or "about.json" not in files:
        raise OutputError("The output is not complete.")
    branch = PREFIX + name
    branches.write(branch, files, f"Output of {name}")
    return branch


def publish(branches: Branches) -> list[str]:
    """Put the output of every target on the site and return the targets.

    ---
    rules: [PUB-01, PUB-02]
    architecture: [ARCH-OUT-01]
    """
    found = [name.removeprefix(PREFIX) for name in branches.names(PREFIX)]
    targets = sorted(filter(_TARGET.fullmatch, found), key=_newest_first)
    if not targets:
        raise OutputError("There is no output to publish yet.")
    site: Files = {".nojekyll": b""}
    abouts = []
    for name in targets:
        files = branches.read(PREFIX + name)
        abouts.append((name, json.loads(files["about.json"])))
        site |= {
            f"{name}/{path}": files[path] for path in files.keys() - {"about.json"}
        }
    site["index.html"] = overview.html(abouts).encode()
    branches.write(SITE, site, f"Publish {', '.join(targets)}")
    return targets


def read_folder(folder: Path) -> Files:
    """Return all files in a folder and its folders."""
    return {
        path.relative_to(folder).as_posix(): path.read_bytes()
        for path in sorted(folder.rglob("*"))
        if path.is_file()
    }


def write_folder(folder: Path, files: Files) -> None:
    """Replace what is in a folder by these files."""
    if folder.exists():
        shutil.rmtree(folder)
    for name, data in files.items():
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)


def _newest_first(name: str) -> tuple[bool, int]:
    return (name != "main", -int(name.removeprefix("pr-")) if name != "main" else 0)
