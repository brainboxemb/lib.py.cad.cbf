"""Write one page that shows how everything is connected.

---
architecture: [ARCH-TRACE-01]
complexity: medium
reason: Most of it is the HTML of one page.
"""

from html import escape
from pathlib import Path
from typing import Any

from tools.trace.links import Trace
from tools.trace.sources import Item

_SECTIONS = (
    ("key point", "Key points"),
    ("choice", "Design choices"),
    ("api", "API"),
    ("rule", "Rules"),
    ("example", "Examples"),
    ("test", "Tests"),
    ("probe", "Probes"),
)
_USERS = (
    ("key point", "Proof for"),
    ("choice", "Design choices"),
    ("api", "Used by"),
    ("example", "Examples"),
    ("test", "Tests"),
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
table { border-collapse: collapse; }
th, td { text-align: left; vertical-align: top; padding: .25rem .75rem .25rem 0; }
td { border-top: 1px solid #8886; }
ul, pre { margin: 0; } ul { padding-left: 1.2rem; }
pre { overflow-x: auto; }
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
        if trace.of_kind(kind):
            parts.append(f"<h2>{title}</h2>")
        parts.extend(_article(trace, item) for item in trace.of_kind(kind))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(parts), encoding="utf-8")


def _article(trace: Trace, item: Item) -> str:
    rows = [("Written in", _file(item.path, item.line)), *_details(trace, item)]
    for kind, title in _USERS:
        users = [user.id for user in trace.users_of(item.id, kind)]
        if users:
            rows.append((title, _ids(trace, users)))
    code = trace.code_for(item.id)
    if code:
        links = [_file(entry.path, entry.line, entry.name) for entry in code]
        rows.append(("Code", "<br>".join(links)))
    cells = "".join(f"<dt>{name}</dt><dd>{value}</dd>" for name, value in rows)
    heading = f"{item.id} · {escape(item.title)}"
    return f"<article id='{item.id}'><h3>{heading}</h3><dl>{cells}</dl></article>"


def _details(trace: Trace, item: Item) -> list[tuple[str, str]]:
    """Return what only this kind of item has."""
    details = item.details
    match item.kind:
        case "key point":
            status = escape(details["status"])
            return [("Status", status), ("Proven by", _ids(trace, item.references))]
        case "api":
            return _api(trace, item)
        case "choice":
            return [("Shown by", _ids(trace, item.references))]
        case "rule":
            return [("Last result", _result(trace, item)), *_scenarios(trace, item)]
        case "example":
            return [("Uses", _ids(trace, item.references))]
        case "test":
            return [
                ("Kind", details["kind"]),
                ("Protects", _ids(trace, item.references)),
                ("Tests", _tests(item)),
            ]
        case _:
            program = escape(f"{details['program']} {details['version']}")
            conclusion = escape(details["conclusion"])
            return [("Program", program), ("Conclusion", conclusion)]


def _scenarios(trace: Trace, item: Item) -> list[tuple[str, str]]:
    """Return the texts of a rule and its scenarios."""
    blocks = item.details["blocks"]
    rows = [
        ("Notes", _text(data["notes"])) for _, _, data in blocks[:1] if "notes" in data
    ]
    cells = "".join(
        f"<tr><td>{escape(title)}</td><td>{_text(data.get('description'))}</td>"
        f"<td>{_text(data.get('notes'))}</td></tr>"
        for _, title, data in blocks[1:]
    )
    heads = "<tr><th>Scenario</th><th>What it does</th><th>Notes</th></tr>"
    rows.append(("Scenarios", f"<table>{heads}{cells}</table>"))
    if item.references:
        rows.append(("Refers to", _ids(trace, item.references)))
    return rows


def _tests(item: Item) -> str:
    fields = ("given", "expect", "notes")
    rows = "".join(
        f"<tr><td>{_link(item.path, test['line'], test['name'])}</td>"
        f"<td>{_text(test['text'])}</td>"
        + "".join(f"<td>{_text(test['header'].get(name))}</td>" for name in fields)
        + "</tr>"
        for test in item.details["tests"]
    )
    heads = "".join(
        f"<th>{name}</th>"
        for name in ("Name", "What it does", "Given", "Expect", "Notes")
    )
    return f"<table><tr>{heads}</tr>{rows}</table>"


def _text(value: object) -> str:
    return escape(str(value or ""))


def _api(trace: Trace, item: Item) -> list[tuple[str, str]]:
    details = item.details
    rows = [("Rules", _ids(trace, details.get("rules") or ()))]
    if details.get("design"):
        rows.append(("Design", _ids(trace, details["design"])))
    if details.get("parameters"):
        parameters = "".join(map(_parameter, details["parameters"]))
        rows.append(("Parameters", f"<ul>{parameters}</ul>"))
    if details.get("values"):
        rows.append(("Values", escape(", ".join(details["values"]))))
    if details.get("returns"):
        rows.append(("Returns", escape(details["returns"])))
    if details.get("limits"):
        rows.append(("Limits", "<br>".join(map(escape, details["limits"]))))
    if details.get("example"):
        rows.append(("Example", f"<pre>{escape(details['example'].strip())}</pre>"))
    return rows


def _parameter(details: dict[str, Any]) -> str:
    kind = f"{details['type']}, {details['unit']}" if "unit" in details else None
    text = f"{details['name']} ({kind or details['type']})"
    if "default" in details:
        text += f", default {details['default']}"
    return f"<li><b>{escape(text)}</b>: {escape(details['description'])}</li>"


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
    return _link(path, line, path if name in (None, path) else f"{name} in {path}")


def _link(path: str, line: int, text: str) -> str:
    return f"<a href='../../{escape(path)}#L{line}'>{escape(text)}</a>"
