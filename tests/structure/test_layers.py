"""Each layer only knows the layers below it.

---
architecture: [ARCH-IR-01, ARCH-MODEL-01, ARCH-EDGE-01]
"""

import ast
import re
from pathlib import Path

import pytest

SOURCE = Path(__file__).parents[2] / "src" / "cbf"
FORBIDDEN = {
    "ir": ("cbf.frontend", "cbf.backends", "cbf.forge"),
    "frontend": ("cbf.backends", "cbf.forge"),
    "frontend/geometry": ("cbf.frontend.solid", "cbf.frontend.sketch"),
    "frontend/solid": ("cbf.frontend.sketch",),
    "backends": ("cbf.frontend", "cbf.forge"),
    "backends/solidcraft": ("cbf.backends.mitcad",),
    "backends/mitcad": ("cbf.backends.solidcraft",),
    "forge": ("cbf.backends.solidcraft", "cbf.backends.mitcad"),
}


@pytest.mark.parametrize("layer", FORBIDDEN)
def test_layer_does_not_import_a_higher_layer(layer):
    """Checks that a layer uses only the layers below it, so that the frontend and the
    backends can change without each other.

    ---
    given: the imports in every file of one layer.
    expect: none of them names a layer in FORBIDDEN.
    """
    for path in (SOURCE / layer).rglob("*.py"):
        for node in ast.walk(ast.parse(path.read_text("utf-8"))):
            names = []
            if isinstance(node, ast.ImportFrom):
                names = [node.module or ""]
            elif isinstance(node, ast.Import):
                names = [alias.name for alias in node.names]
            for name in names:
                assert not name.startswith(FORBIDDEN[layer]), f"{path}: {name}"


PROGRAMS = SOURCE / "backends"
SHARED = sorted(
    path
    for path in SOURCE.rglob("*.py")
    if path != PROGRAMS / "__init__.py"  # The list of backends to choose from.
    and not path.is_relative_to(PROGRAMS / "solidcraft")
    and not path.is_relative_to(PROGRAMS / "mitcad")
)
NOTATION = re.compile(
    r"solidcraft|mitcad"  # the programs themselves
    r"|\bsolid\.\w|\bfile\.\w|add_feature|body_topology|model_query"  # their commands
    r"|\bE\{|F\d+:|:?blend\(|(fillet|chamfer)\(E|offset_cap"  # names of edges and faces
    r"|^[+-][xyz]$|^side\d$|\bBody\d",
    re.IGNORECASE,
)


def written(tree):
    """Give every name and text in the code, but not the documentation."""
    documentation = {
        id(node.value) for node in ast.walk(tree) if isinstance(node, ast.Expr)
    }
    for node in ast.walk(tree):
        is_text = isinstance(node, ast.Constant) and isinstance(node.value, str)
        if is_text and id(node) not in documentation:
            yield node.value
        for field in ("id", "attr", "name", "arg"):
            if isinstance(name := getattr(node, field, None), str):
                yield name


@pytest.mark.parametrize("path", SHARED, ids=lambda path: str(path.relative_to(SOURCE)))
def test_shared_code_does_not_know_a_cad_program(path):
    """Checks that only the folder of a CAD program knows its commands and how it writes
    names. It reads every name and text in the shared code.

    ---
    given: all names and texts in the code outside the folders of the CAD programs.
    expect: >-
      no name of a program, and nothing that looks like its commands or its names for
      faces and edges. Documentation may mention them.
    """
    found = written(ast.parse(path.read_text("utf-8")))

    assert [text for text in found if NOTATION.search(text)] == []


@pytest.mark.parametrize(
    "code", ['x.startswith("E{")', 'if ":blend(" in x: ...', "MitCad()", 'f"F1:{x}"']
)
def test_the_check_for_cad_programs_notices(code):
    """Checks the check above itself: it must really find code that knows a CAD program,
    and not just approve everything.

    ---
    given: small pieces of code that do know a CAD program.
    expect: the check finds each of them.
    """
    assert any(map(NOTATION.search, written(ast.parse(code))))
