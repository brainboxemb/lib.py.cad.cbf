"""Read the YAML header at the end of a docstring.

---
architecture: [ARCH-TRACE-01]
"""

import ast
import re
from typing import Any

import yaml

_HEADER = re.compile(r"^---\n(.*?)(?:\n---\s*)?\Z", re.S | re.M)


def read_header(node: ast.AST) -> dict[str, Any]:
    """Return the header of a file, class or function; empty when it has none."""
    header = _HEADER.search(ast.get_docstring(node) or "")
    return yaml.safe_load(header[1]) if header else {}


def read_purpose(tree: ast.Module) -> str:
    """Return the text of a file above its header."""
    text = _HEADER.sub("", ast.get_docstring(tree) or "")
    return " ".join(text.split())
