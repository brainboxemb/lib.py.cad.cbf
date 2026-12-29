"""Read the YAML in a docstring, and in a feature file.

---
architecture: [ARCH-TRACE-01]
"""

import ast
import re
from typing import Any

import yaml

_HEADER = re.compile(r"^---\n(.*?)(?:\n---\s*)?\Z", re.S | re.M)

_BLOCK = re.compile(
    r"^[ \t]*(?P<kind>Feature|Rule|Scenario)(?: Outline)?:[ \t]*(?P<title>[^\n]*)\n"
    r"(?:[ \t]*# ---\n(?P<yaml>.*?)^[ \t]*# ---$)?",
    re.S | re.M,
)


def read_header(node: ast.AST) -> dict[str, Any]:
    """Return the header of a file, class or function; empty when it has none."""
    header = _HEADER.search(ast.get_docstring(node) or "")
    return yaml.safe_load(header[1]) if header else {}


def read_purpose(node: ast.AST) -> str:
    """Return the text of a file or a function above its header."""
    text = _HEADER.sub("", ast.get_docstring(node) or "")
    return " ".join(text.split())


def read_blocks(text: str) -> list[tuple[str, str, dict[str, Any]]]:
    """Return the kind, the title and the YAML of every rule and scenario.

    The YAML stands in comments. Behave would read a line of plain text that happens to
    start with a word such as "and" as a step.
    """
    return [
        (match["kind"], match["title"].strip(), _uncomment(match["yaml"] or ""))
        for match in _BLOCK.finditer(text)
    ]


def _uncomment(text: str) -> dict[str, Any]:
    lines = [line.strip().removeprefix("#")[1:] for line in text.splitlines()]
    return yaml.safe_load("\n".join(lines)) or {}
