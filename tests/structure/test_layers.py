"""Each layer only knows the layers below it.

---
architecture: [ARCH-IR-01, ARCH-MODEL-01]
"""

import ast
from pathlib import Path

import pytest

SOURCE = Path(__file__).parents[2] / "src" / "cbf"
FORBIDDEN = {
    "ir": ("cbf.frontend", "cbf.backends", "cbf.forge"),
    "frontend": ("cbf.backends", "cbf.forge"),
    "frontend/geometry": ("cbf.frontend.solid",),
    "backends": ("cbf.frontend", "cbf.forge"),
    "backends/solidcraft": ("cbf.backends.mitcad",),
    "backends/mitcad": ("cbf.backends.solidcraft",),
    "forge": ("cbf.backends.solidcraft", "cbf.backends.mitcad"),
}


@pytest.mark.parametrize("layer", FORBIDDEN)
def test_layer_does_not_import_a_higher_layer(layer):
    """Test: the imports in every file of one layer.
    Expect: none of them names a layer in FORBIDDEN.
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
