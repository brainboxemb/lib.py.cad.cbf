"""Write one page with every example: its code, pictures and measurements.

---
architecture: [ARCH-OUT-01]
complexity: medium
reason: Most of it is the HTML of one page.
"""

import json
import math
from dataclasses import dataclass, field
from html import escape
from itertools import groupby
from typing import Any

NAMES = {"solidcraft": "SolidCraft", "mitcad": "MitCAD"}
DESIGN_ENDINGS = {"solidcraft": ".sc", "mitcad": ".mitcad"}
STYLE = """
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
.noted { border-left: 3px solid #8886; padding-left: .75rem; }
"""


@dataclass(frozen=True)
class Example:
    """One example and what each CAD program made of it."""

    name: str
    """Its place in examples/, such as solid/operations/plate."""
    title: str
    code: str
    results: dict[str, dict[str, Any]]
    files: dict[str, bytes] = field(default_factory=dict)
    """The generated files, by their place in the folder of the example."""
    path: str = ""
    api: dict[str, str] = field(default_factory=dict)
    """The functions that it shows, and the file that defines each."""
    differs: dict[str, Any] = field(default_factory=dict)
    """The difference in volume that the example expects, in mm3, and the reason."""

    @property
    def category(self) -> str:
        return self.name.rpartition("/")[0]

    @property
    def problems(self) -> list[str]:
        found = [
            f"{NAMES[program]}: {result['problem']}"
            for program, result in self.results.items()
            if result["problem"]
        ]
        if len(self.results) > 1 and not found:
            found.extend(self._compare([r["solids"] for r in self.results.values()]))
        return found

    def _compare(self, results: list[list[dict[str, Any]]]) -> list[str]:
        """Compare the programs; a difference must be the one that the example notes."""
        if not self.differs:
            return [] if _agree(results) else ["the CAD programs do not agree"]
        if _agree(results):
            return ["the CAD programs agree, but the example notes a difference"]
        volumes = [sum(solid["volume"] for solid in solids) for solids in results]
        difference = max(volumes) - min(volumes)
        is_noted = math.isclose(
            difference, self.differs["volume"], abs_tol=1e-6 * max(volumes)
        )
        if is_noted and _agree(results, with_volume=False):
            return []
        return ["the CAD programs differ in another way than the example notes"]


def html(
    examples: list[Example], title: str = "CBF examples", source: str = "../../"
) -> str:
    """Return the page as one file, with the pictures inside it.

    Links to the model files and the API start with source: a folder or an address.
    """
    groups = [
        (category, list(group))
        for category, group in groupby(examples, lambda item: item.category)
    ]
    return "\n".join(
        [
            "<!doctype html><html lang='en'><meta charset='utf-8'>",
            "<meta name='viewport' content='width=device-width'>",
            f"<title>{escape(title)}</title><style>{STYLE}</style>",
            f"<h1>{escape(title)}</h1>",
            "<p>Every example is built, drawn and measured by the CAD programs.</p>",
            *(_contents(category, group) for category, group in groups),
            *(
                text
                for category, group in groups
                for text in (
                    f"<h2>{escape(_words(category))}</h2>",
                    *(_section(item, source) for item in group),
                )
            ),
        ]
    )


def _words(category: str) -> str:
    """Turn the folder solid/shapes into the heading Solid: shapes."""
    return category.replace("/", ": ").capitalize()


def _contents(category: str, group: list[Example]) -> str:
    links = "".join(
        f"<li><a href='#{escape(item.name)}'>{escape(item.title)}</a></li>"
        for item in group
    )
    return f"<p><b>{escape(_words(category))}</b></p><ul>{links}</ul>"


def _section(item: Example, source: str) -> str:
    pictures = "".join(
        f"<figure><img alt='{escape(item.title)} {NAMES[program]}' "
        f"src='{escape(item.name)}/{program}/picture.png'>"
        f"<figcaption>{NAMES[program]}</figcaption></figure>"
        for program in item.results
        if f"{program}/picture.png" in item.files
    )
    problems = "".join(f"<p class='failed'>{escape(p)}</p>" for p in item.problems)
    if item.differs and len(item.results) > 1 and not item.problems:
        problems = f"<p class='noted'>{escape(_difference(item.differs))}</p>"
    commands = "".join(
        f"<details><summary>Commands for {NAMES[program]} "
        f"({len(result['commands'])})</summary>"
        f"<pre>{escape(_commands(result['commands']))}</pre></details>"
        for program, result in item.results.items()
    )
    api = ", ".join(
        f"<a href='{escape(source + path)}'>{escape(name)}</a>"
        for name, path in item.api.items()
    )
    return (
        f"<section id='{escape(item.name)}'><h3>{escape(item.title)}</h3>{problems}"
        f"<p><a href='{escape(source + item.path)}'>{escape(item.path)}</a><br>"
        f"API: {api}</p>"
        f"<div class='pictures'>{pictures}</div>"
        f"<pre>{escape(item.code.strip())}</pre>{_table(item)}{commands}{_files(item)}</section>"
    )


def _difference(differs: dict[str, Any]) -> str:
    return (
        f"The volumes differ by {differs['volume']:,.3f} mm³, as expected. "
        f"{differs['reason']}"
    )


def _files(item: Example) -> str:
    links = ", ".join(
        f"<a href='{escape(item.name)}/{escape(path)}'>{escape(path)}</a>"
        for path in item.files
    )
    return f"<p>Files: {links}</p>"


def _table(item: Example) -> str:
    rows = "".join(
        f"<tr><th>{NAMES[program]}</th><td>{len(result['solids'])}</td>"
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


def _agree(results: list[list[dict[str, Any]]], with_volume: bool = True) -> bool:
    """Compare the solids of all programs; their order may differ."""
    first, *others = (
        sorted(_numbers(solid, with_volume) for solid in solids) for solids in results
    )
    return all(
        len(first) == len(other)
        and all(
            math.isclose(a, b, rel_tol=1e-6, abs_tol=1e-6)
            for one, two in zip(first, other, strict=True)
            for a, b in zip(one, two, strict=True)
        )
        for other in others
    )


def _numbers(solid: dict[str, Any], with_volume: bool) -> list[float]:
    box = [*solid["minimum"], *solid["maximum"]]
    return [*box, solid["volume"]] if with_volume else box
