"""Write the index of the probes, with the choices that came from them.

---
architecture: [ARCH-TRACE-01]
"""

import re
from typing import TYPE_CHECKING

from tools.trace.sources import Item

if TYPE_CHECKING:
    from tools.trace.links import Trace

_PROGRAMS = {"solidcraft": "SolidCraft", "mitcad": "MitCAD"}


def write(trace: "Trace") -> str:
    """Return the whole page; everything comes from the headers of the probes."""
    probes = sorted(trace.of_kind("probe"), key=lambda probe: probe.id)
    lines = [
        "# Index of the probes",
        "",
        f"A probe asks a running CAD program how it behaves. There are {len(probes)}.",
        "This page is made from the probes and the choices. Do not change it by hand.",
    ]
    topic = ""
    for probe in probes:
        if (new := probe.id.split("-")[1]) != topic:
            topic = new
            lines += ["", f"## {topic.capitalize()}", ""]
            lines += ["| Probe | Program | Question | Answer | Choices |"]
            lines += ["| --- | --- | --- | --- | --- |"]
        details = probe.details
        choices = trace.users_of(probe.id, "choice")
        cells = [
            f"[{probe.id}](../../{probe.path})",
            f"{_PROGRAMS.get(details['program'])} {details['version']}",
            _cell(details["question"]),
            _cell(details["conclusion"]),
            "<br>".join(map(_link, choices)),
        ]
        lines.append(f"| {' | '.join(cells)} |")
    return "\n".join(lines) + "\n"


def _cell(value: object) -> str:
    return " ".join(str(value).split()).replace("|", "\\|")


def _link(choice: Item) -> str:
    """Link to the heading of a choice, by the name that a browser gives it."""
    heading = f"{choice.id}. {choice.title}".lower()
    anchor = re.sub(r"[^\w\- ]", "", heading).replace(" ", "-")
    return f"[{choice.id}]({choice.path.rsplit('/', 1)[-1]}#{anchor})"
