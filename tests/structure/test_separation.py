"""The library and its tests work without the tools of this repository.

---
architecture: [ARCH-REPO-01]
"""

import ast
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[2]


@pytest.mark.parametrize("folder", ["src", "tests", "features", "probes", "examples"])
def test_the_library_does_not_import_the_tools(folder):
    """Test: the imports in every Python file of src, tests, features, probes
    and examples.
    Expect: none of them comes from tools/.
    """
    for path in (ROOT / folder).rglob("*.py"):
        for node in ast.walk(ast.parse(path.read_text("utf-8"))):
            names = []
            if isinstance(node, ast.ImportFrom):
                names = [node.module or ""]
            elif isinstance(node, ast.Import):
                names = [alias.name for alias in node.names]
            for name in names:
                assert name.split(".")[0] != "tools", f"{path}: {name}"
