"""The first page of the site: which output there is.

---
architecture: [ARCH-OUT-01]
"""

from html import escape
from typing import Any

from tools.gallery.page import STYLE


def html(targets: list[tuple[str, dict[str, Any]]]) -> str:
    """Return the overview. Text from a branch is always shown as plain text."""
    rows = "".join(_row(name, about) for name, about in targets)
    return "\n".join(
        [
            "<!doctype html><html lang='en'><meta charset='utf-8'>",
            "<meta name='viewport' content='width=device-width'>",
            f"<title>CBF output</title><style>{STYLE}</style><h1>CBF output</h1>",
            "<div class='table'><table><tr><th>Output</th><th>Commit</th>",
            f"<th>Examples</th><th>Result</th></tr>{rows}</table></div>",
        ]
    )


def _row(name: str, about: dict[str, Any]) -> str:
    label = "main" if name == "main" else f"Pull request {name.removeprefix('pr-')}"
    commit = escape(str(about["commit"])[:7])
    run = str(about["run"])
    if run.startswith("https://github.com/"):
        commit = f"<a href='{escape(run)}'>{commit}</a>"
    examples = "<br>".join(escape(str(title)) for title in about["examples"])
    problems = "<br>".join(escape(str(text)) for text in about["problems"])
    result = f"<span class='failed'>{problems}</span>" if problems else "ok"
    return (
        f"<tr><td><a href='{name}/'>{label}</a></td><td>{commit}</td>"
        f"<td>{examples}</td><td>{result}</td></tr>"
    )
