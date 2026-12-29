"""Read the choices in the detailed design, and compare them with their probes.

---
architecture: [ARCH-TRACE-01]
"""

import re
from typing import TYPE_CHECKING

from tools.areas import Area
from tools.trace.sources import Item

if TYPE_CHECKING:
    from tools.trace.links import Trace

_CHOICE = re.compile(r"^### (?P<id>DESIGN-[A-Z]+-\d+)\. (?P<title>.+)$", re.M)
_PROBE = re.compile(r"\bPROBE-[A-Z]+-\d+")
_PROGRAM = re.compile(r"^\| (?P<name>\w+)(?: (?P<version>[\d.]+)|, no probe) \|", re.M)


def read(area: Area) -> list[Item]:
    """Return every choice, with the versions that it was tried with."""
    items = []
    for path in sorted(area.design.glob("*.md")):
        text = path.read_text("utf-8")
        starts = [match.start() for match in _CHOICE.finditer(text)]
        for start, end in zip(starts, [*starts[1:], len(text)], strict=False):
            body = text[start:end]
            title = _CHOICE.match(body)
            rows = _PROGRAM.finditer(body)
            versions = {row["name"].lower(): row["version"] for row in rows}
            items.append(
                Item(
                    title["id"],
                    "choice",
                    title["title"],
                    path.relative_to(area.root).as_posix(),
                    text.count("\n", 0, start) + 1,
                    tuple(dict.fromkeys(_PROBE.findall(body))),
                    {"versions": versions, "is_later": "| **Later**" in body},
                )
            )
    return items


def check(trace: "Trace", choice: Item) -> list[str]:
    """Report a choice without a function, or with another version than its probes."""
    used = trace.users_of(choice.id, "api") or trace.code_for(choice.id)
    is_loose = not used and not choice.details["is_later"]
    problems = ["belongs to no function"] if is_loose else []
    tried: dict[str, set[str]] = {}
    for name in choice.references:
        if name in trace.items:
            probe = trace.items[name].details
            tried.setdefault(probe["program"], set()).add(str(probe["version"]))
    versions = choice.details["versions"]
    for program in sorted(tried.keys() | versions.keys()):
        if program not in versions:
            problems.append(f"has a probe for {program}, but says nothing about it")
        elif tried.get(program, {None}) != {versions[program]}:
            ran = " and ".join(sorted(tried.get(program, {"none"})))
            problems.append(
                f"says {program} {versions[program] or 'without a probe'}, but the "
                f"version of its probes is {ran}: look at the choice again"
            )
    return problems
