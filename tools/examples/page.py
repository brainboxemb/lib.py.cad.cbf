"""Write one page with every example: its code, pictures and measurements."""

import ast
import base64
import json
import math
from dataclasses import dataclass
from html import escape
from pathlib import Path
from typing import Any

_NAMES = {"solidcraft": "SolidCraft", "mitcad": "MitCAD"}
_STYLE = """
:root { color-scheme: light dark; }
body { font: 16px/1.5 system-ui, sans-serif; max-width: 70rem; margin: 2rem auto;
       padding: 0 1rem; }
section { border-top: 1px solid #8886; padding: 1rem 0 2rem; }
.pictures { display: grid; gap: 1rem;
            grid-template-columns: repeat(auto-fit, minmax(18rem, 1fr)); }
figure { margin: 0; }
img { width: 100%; background: #f4f5f7; border-radius: 6px; }
pre { overflow-x: auto; padding: .75rem 1rem; background: #8881; border-radius: 6px;
      font-size: .875rem; }
.table { overflow-x: auto; }
table { border-collapse: collapse; }
th, td { text-align: left; padding: .25rem 1.5rem .25rem 0; white-space: nowrap;
         font-variant-numeric: tabular-nums; }
summary { cursor: pointer; margin-top: .75rem; }
.failed { color: #d03b3b; font-weight: 600; }
"""


@dataclass(frozen=True)
class Example:
    """One example and what each CAD program made of it."""

    name: str
    title: str
    code: str
    results: dict[str, dict[str, Any]]
    pictures: dict[str, bytes]

    @property
    def problems(self) -> list[str]:
        found = [
            f"{_NAMES[program]}: {result['problem']}"
            for program, result in self.results.items()
            if result["problem"]
        ]
        if not self.results:
            found.append("not built in any CAD program")
        elif not found and not _agree([r["solids"] for r in self.results.values()]):
            found.append("the CAD programs do not agree")
        return found


def read(root: Path, output: Path) -> list[Example]:
    """Combine the example files with the results of every CAD program."""
    examples = []
    for path in sorted((root / "examples").glob("*.py")):
        code = path.read_text("utf-8")
        results, pictures = {}, {}
        for program in _NAMES:
            result = output / program / f"{path.stem}.json"
            if result.exists():
                results[program] = json.loads(result.read_text("utf-8"))
            picture = output / program / f"{path.stem}.png"
            if picture.exists():
                pictures[program] = picture.read_bytes()
        title = (ast.get_docstring(ast.parse(code)) or path.stem).splitlines()[0]
        examples.append(Example(path.stem, title, code, results, pictures))
    return examples


def html(examples: list[Example]) -> str:
    """Return the page as one file, with the pictures inside it."""
    links = "".join(
        f"<li><a href='#{item.name}'>{escape(item.title)}</a></li>" for item in examples
    )
    return "\n".join(
        [
            "<!doctype html><html lang='en'><meta charset='utf-8'>",
            "<meta name='viewport' content='width=device-width'>",
            f"<title>CBF examples</title><style>{_STYLE}</style>",
            "<h1>CBF examples</h1>",
            "<p>Every example is built, drawn and measured by the CAD programs.</p>",
            f"<ul>{links}</ul>",
            *map(_section, examples),
        ]
    )


def summary(examples: list[Example]) -> str:
    """Return a short table in Markdown for the GitHub run."""
    lines = [
        f"| Example | {' | '.join(_NAMES.values())} | Result |",
        f"| --- | {'--- | ' * len(_NAMES)}--- |",
    ]
    for item in examples:
        volumes = [
            _volume(item.results[program]["solids"]) if program in item.results else "-"
            for program in _NAMES
        ]
        result = "; ".join(item.problems) or "ok"
        lines.append(f"| {item.title} | {' | '.join(volumes)} | {result} |")
    return "\n".join(lines) + "\n"


def _section(item: Example) -> str:
    pictures = "".join(
        f"<figure><img alt='{escape(item.title)} {_NAMES[program]}' "
        f"src='data:image/png;base64,{base64.b64encode(data).decode()}'>"
        f"<figcaption>{_NAMES[program]}</figcaption></figure>"
        for program, data in item.pictures.items()
    )
    problems = "".join(f"<p class='failed'>{escape(p)}</p>" for p in item.problems)
    commands = "".join(
        f"<details><summary>Commands for {_NAMES[program]} "
        f"({len(result['commands'])})</summary>"
        f"<pre>{escape(_commands(result['commands']))}</pre></details>"
        for program, result in item.results.items()
    )
    return (
        f"<section id='{item.name}'><h2>{escape(item.title)}</h2>{problems}"
        f"<div class='pictures'>{pictures}</div>"
        f"<pre>{escape(item.code.strip())}</pre>{_table(item)}{commands}</section>"
    )


def _table(item: Example) -> str:
    rows = "".join(
        f"<tr><th>{_NAMES[program]}</th><td>{len(result['solids'])}</td>"
        f"<td>{_volume(result['solids'])}</td><td>{_size(result['solids'])}</td></tr>"
        for program, result in item.results.items()
    )
    return (
        "<div class='table'><table><tr><th>Measured in</th><th>Solids</th>"
        f"<th>Volume</th><th>Size</th></tr>{rows}</table></div>"
    )


def _volume(solids: list[dict[str, Any]]) -> str:
    return f"{sum(solid['volume'] for solid in solids):,.3f} mm³" if solids else "-"


def _size(solids: list[dict[str, Any]]) -> str:
    if not solids:
        return "-"
    sizes = [
        max(solid["maximum"][axis] for solid in solids)
        - min(solid["minimum"][axis] for solid in solids)
        for axis in range(3)
    ]
    return " x ".join(f"{size:.6g}" for size in sizes) + " mm"


def _commands(commands: list[dict[str, Any]]) -> str:
    return "\n".join(
        f"{item['name']} {json.dumps(item['params'])}" for item in commands
    )


def _agree(results: list[list[dict[str, Any]]]) -> bool:
    """Compare the solids of all programs; their order may differ."""
    first, *others = (sorted(map(_numbers, solids)) for solids in results)
    return all(
        len(first) == len(other)
        and all(
            math.isclose(a, b, rel_tol=1e-6, abs_tol=1e-6)
            for one, two in zip(first, other, strict=True)
            for a, b in zip(one, two, strict=True)
        )
        for other in others
    )


def _numbers(solid: dict[str, Any]) -> list[float]:
    return [*solid["minimum"], *solid["maximum"], solid["volume"]]
