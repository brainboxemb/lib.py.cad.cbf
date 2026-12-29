"""Warn about a file or a function that grows beyond the level of its file.

---
architecture: [ARCH-COMPLEXITY-01]
"""

import ast
import json
import re
import subprocess
import sys
import tomllib
from pathlib import Path

from tools.areas import Area
from tools.headers import read_header

LEVELS = tomllib.loads(Path(__file__).with_suffix(".toml").read_text("utf-8"))
_FUNCTION = re.compile(r"`(?P<name>.+)` is too complex \((?P<choices>\d+) > ")


def find(area: Area) -> list[str]:
    """Return a warning for everything that is larger than its level allows."""
    functions = _functions(area)
    warnings = []
    for path in area.files:
        text = path.read_text("utf-8")
        tree = ast.parse(text)
        header = read_header(tree)
        level = header.get("complexity", "low")
        place = path.relative_to(area.root).as_posix()
        if level not in LEVELS:
            warnings.append(f"{place}: complexity is {', '.join(LEVELS)}, not {level}")
            continue
        if level != "low" and not header.get("reason"):
            warnings.append(f"{place}: complexity {level} needs a reason")
        limit = LEVELS[level]
        lines = len(text.splitlines()) - _explanation(tree)
        if lines > limit["lines"]:
            warnings.append(
                f"{place}: {lines} lines, {level} is up to {limit['lines']}"
            )
        warnings += [
            f"{place}:{line}: {name} makes {choices} choices, "
            f"{level} is up to {limit['choices']}"
            for line, name, choices in functions.get(path.resolve(), ())
            if choices > limit["choices"]
        ]
    return warnings


def _explanation(tree: ast.Module) -> int:
    """Count the lines of the text at the top, so that explaining costs nothing."""
    return tree.body[0].end_lineno if ast.get_docstring(tree) else 0


def _functions(area: Area) -> dict[Path, list[tuple[int, str, int]]]:
    """Let Ruff count the choices in every function, by file."""
    command = [sys.executable, "-m", "ruff", "check", "--select=C901", "--exit-zero"]
    options = ["--config=lint.mccabe.max-complexity=0", "--output-format=json"]
    done = subprocess.run(
        [*command, *options, *area.python],
        cwd=area.root,
        capture_output=True,
        encoding="utf-8",
        check=True,
    )
    found: dict[Path, list[tuple[int, str, int]]] = {}
    for item in json.loads(done.stdout):
        if match := _FUNCTION.search(item["message"]):
            function = (item["location"]["row"], match["name"], int(match["choices"]))
            found.setdefault(Path(item["filename"]).resolve(), []).append(function)
    return found
