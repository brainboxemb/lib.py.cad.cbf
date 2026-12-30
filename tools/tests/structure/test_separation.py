"""The library, the runner and the tools keep to their own side.

---
architecture: [ARCH-REPO-01]
"""

import ast
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[3]


@pytest.mark.parametrize(
    ("folder", "strangers"),
    [
        ("src", {"runner", "tools"}),
        ("examples", {"runner", "tools"}),
        ("probes", {"runner", "tools"}),
        ("tests", {"runner", "tools"}),
        ("features", {"tools"}),
        ("runner", {"tools"}),
    ],
)
def test_a_side_does_not_import_what_it_may_not_know(folder, strangers):
    """Checks that the library, the runner and the tools stay separate: each may import
    only what is allowed for its folder.

    ---
    given: the imports in every Python file of a folder.
    expect: >-
      the library knows only itself, its measurements may also use the runner, and only
      the tools know the tools.
    """
    paths = list((ROOT / folder).rglob("*.py"))
    assert paths
    for path in paths:
        for node in ast.walk(ast.parse(path.read_text("utf-8"))):
            names = []
            if isinstance(node, ast.ImportFrom):
                names = [node.module or ""]
            elif isinstance(node, ast.Import):
                names = [alias.name for alias in node.names]
            used = {name.split(".")[0] for name in names}
            assert not used & strangers, path


def test_the_package_holds_only_the_library():
    """Checks that a model author who installs CBF does not also get the runner and the
    tools.

    ---
    given: the folders that go into the package that a model author installs.
    expect: only src/cbf.
    """
    project = tomllib.loads((ROOT / "pyproject.toml").read_text("utf-8"))

    wheel = project["tool"]["hatch"]["build"]["targets"]["wheel"]
    assert wheel["packages"] == ["src/cbf"]


def test_the_architecture_of_the_library_is_about_the_library():
    """Checks that the pages for the library do not explain how we test, check or
    publish it.

    ---
    given: the pages in docs/, without the agreed changes in docs/changes.
    expect: >-
      none names check.py, GitHub Actions, the runner or the tools; how we develop CBF
      has its own pages.
    notes: A change can be about anything, also about how we work.
    """
    changes = ROOT / "docs" / "changes"
    for path in (ROOT / "docs").rglob("*.md"):
        if path.is_relative_to(changes):
            continue
        text = path.read_text("utf-8")
        for word in ("check.py", "GitHub", "runner/", "tools/"):
            assert word not in text, f"{path}: {word}"
