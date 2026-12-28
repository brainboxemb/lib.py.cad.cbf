"""Write one page that shows how everything is connected."""

from html import escape
from pathlib import Path

from tools.trace.links import Trace
from tools.trace.sources import Item

_SECTIONS = (
    ("key point", "Key points"),
    ("rule", "Rules"),
    ("probe", "Probes"),
)
_STYLE = """
:root { color-scheme: light dark; }
body { font: 16px/1.5 system-ui, sans-serif; max-width: 60rem; margin: 2rem auto;
       padding: 0 1rem; }
article { border-top: 1px solid #8886; padding: .75rem 0; }
article:target { border-left: 4px solid #2a78d6; padding-left: 1rem; }
h3 { margin: 0; font-size: 1rem; }
dl { display: grid; grid-template-columns: 8rem 1fr; gap: .25rem 1rem;
     margin: .5rem 0; }
dt { opacity: .7; } dd { margin: 0; overflow-wrap: anywhere; }
.failed { color: #d03b3b; font-weight: 600; }
"""


def write(trace: Trace, path: Path) -> None:
    """Write the overview; links to files are relative to the page."""
    parts = [
        "<!doctype html><html lang='en'><meta charset='utf-8'>",
        "<meta name='viewport' content='width=device-width'>",
        f"<title>CBF references</title><style>{_STYLE}</style><h1>CBF references</h1>",
    ]
    if trace.problems:
        rows = "".join(f"<li>{escape(text)}</li>" for text in trace.problems)
        parts.append(f"<h2 class='failed'>Problems</h2><ul>{rows}</ul>")
    for kind, title in _SECTIONS:
        parts.append(f"<h2>{title}</h2>")
        items = [item for item in trace.items.values() if item.kind == kind]
        parts.extend(_article(trace, item) for item in items)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(parts), encoding="utf-8")


def _article(trace: Trace, item: Item) -> str:
    rows = [("Written in", _file(item.path, item.line))]
    if item.kind == "key point":
        rows.append(("Status", escape(item.details["status"])))
        rows.append(("Proven by", _ids(trace, item.details.get("proven_by") or ())))
    if item.kind == "probe":
        program = f"{item.details['program']} {item.details['version']}"
        rows.append(("Program", escape(program)))
        rows.append(("Conclusion", escape(item.details["conclusion"])))
    if item.kind == "rule":
        rows.append(("Last result", _result(trace, item)))
    key_points = [point.id for point in trace.key_points_for(item.id)]
    if key_points:
        rows.append(("Proof for", _ids(trace, key_points)))
    code = trace.code_for(item.id)
    if code:
        links = [_file(entry.path, entry.line, entry.name) for entry in code]
        rows.append(("Code", "<br>".join(links)))
    cells = "".join(f"<dt>{name}</dt><dd>{value}</dd>" for name, value in rows)
    heading = f"{item.id} · {escape(item.title)}"
    return f"<article id='{item.id}'><h3>{heading}</h3><dl>{cells}</dl></article>"


def _result(trace: Trace, item: Item) -> str:
    results = trace.results_for(item.id)
    if not results:
        return "not run"
    failed = [result for result in results if not result["passed"]]
    measured = sum(result["cad"] for result in results)
    text = f"{len(results)} scenarios, {measured} measured in a CAD program"
    if failed:
        return f"<span class='failed'>{len(failed)} failed</span> of {text}"
    return f"passed: {text}"


def _ids(trace: Trace, names) -> str:
    return ", ".join(
        f"<a href='#{name}'>{name}</a>" if name in trace.items else escape(name)
        for name in names
    )


def _file(path: str, line: int, name: str | None = None) -> str:
    text = path if name in (None, path) else f"{name} in {path}"
    return f"<a href='../../{escape(path)}#L{line}'>{escape(text)}</a>"
