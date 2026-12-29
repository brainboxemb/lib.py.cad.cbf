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
    for path in _files(area):
        text = path.read_text("utf-8")
        header = read_header(ast.parse(text))
        level = header.get("complexity", "low")
        place = path.relative_to(area.root).as_posix()
        if level not in LEVELS:
            warnings.append(f"{place}: complexity is {', '.join(LEVELS)}, not {level}")
            continue
        if level != "low" and not header.get("reason"):
            warnings.append(f"{place}: complexity {level} needs a reason")
        limit = LEVELS[level]
        lines = len(text.splitlines())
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


def _files(area: Area) -> list[Path]:
    paths = [area.root / name for name in area.style]
    found = [
        file
        for path in paths
        for file in (path.rglob("*.py") if path.is_dir() else [path])
    ]
    return sorted(found)


def _functions(area: Area) -> dict[Path, list[tuple[int, str, int]]]:
    """Let Ruff count the choices in every function, by file."""
    command = [sys.executable, "-m", "ruff", "check", "--select=C901", "--exit-zero"]
    options = ["--config=lint.mccabe.max-complexity=0", "--output-format=json"]
    done = subprocess.run(
        [*command, *options, *area.style],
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
