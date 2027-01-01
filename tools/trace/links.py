"""Connect everything that was read, and report what does not fit.

---
architecture: [ARCH-TRACE-01]
complexity: medium
reason: A list of checks, one for each kind of item.
"""

import json
from collections import Counter
from dataclasses import dataclass
from typing import Any

from tools.areas import Area
from tools.trace import api_index, choices, probe_index, sources
from tools.trace.sources import REFERENCE_KEYS, Code, Item, Module


@dataclass(frozen=True)
class Trace:
    """Everything in one part of the repository that has an id, and who uses it."""

    items: dict[str, Item]
    code: list[Code]
    results: list[dict[str, Any]]
    problems: list[str]

    def of_kind(self, kind: str) -> list[Item]:
        return [item for item in self.items.values() if item.kind == kind]

    def code_for(self, item_id: str) -> list[Code]:
        return [code for code in self.code if item_id in code.references]

    def users_of(self, item_id: str, kind: str) -> list[Item]:
        """Return the items of one kind that refer to an id."""
        return [item for item in self.of_kind(kind) if item_id in item.references]

    def results_for(self, rule_id: str) -> list[dict[str, Any]]:
        return [result for result in self.results if rule_id in result["rules"]]


def read(area: Area) -> Trace:
    """Read one part of the repository and check every reference."""
    found = [*sources.read_items(area), *choices.read(area)]
    items = {item.id: item for item in found}
    trace = Trace(items, sources.read_code(area), _latest_results(area), [])
    trace.problems.extend(_problems(trace, found))
    if area.overview:
        known = sources.read_overview(area)
        trace.problems.extend(
            f"{item.path} {item.id} has no link in {area.overview}"
            for item in trace.of_kind("key point")
            if item.path not in known
        )
    if area.design.is_dir():
        pages = {
            area.design / "probes.md": probe_index.write(trace),
            area.api / "README.md": api_index.write(trace),
        }
        trace.problems.extend(
            f"{page.relative_to(area.root).as_posix()} is out of date; write it with "
            "python -m tools.trace"
            for page, text in pages.items()
            if not page.is_file() or page.read_text("utf-8") != text
        )
    return trace


def _latest_results(area: Area) -> list[dict[str, Any]]:
    """Return the last result of every scenario."""
    latest = {}
    paths = area.results.glob("*.json")
    for path in sorted(paths, key=lambda path: path.stat().st_mtime):
        for result in json.loads(path.read_text("utf-8")):
            latest[result["place"]] = result
    return list(latest.values())


def _problems(trace: Trace, found: list[Item]) -> list[str]:
    counts = Counter(item.id for item in found)
    problems = [f"{name} is defined {n} times" for name, n in counts.items() if n > 1]
    for user in (*trace.code, *trace.items.values()):
        problems += [
            f"{user.path}:{user.line} refers to {name}, which does not exist"
            for name in user.references
            if name not in trace.items
        ]
    for file in trace.code:
        if isinstance(file, Module):
            problems += [f"{file.path} {text}" for text in _check_file(file)]
    for item in trace.items.values():
        place = f"{item.path}:{item.line} {item.id}"
        problems += [f"{place} {text}" for text in _CHECKS[item.kind](trace, item)]
    return problems


def _check_file(file: Module) -> list[str]:
    problems = [] if file.purpose else ["does not say what it is for"]
    if file.has_code and not file.references:
        problems.append("has no header that refers to a key point, a rule or an API")
    return problems


def _check_key_point(trace: Trace, item: Item) -> list[str]:
    problems = [] if item.references else ["has no proof"]
    used = trace.code_for(item.id) or trace.users_of(item.id, "test")
    if item.details.get("status") == "accepted" and not used:
        problems.append("is accepted but not used by any code or test")
    return problems


def _check_api(trace: Trace, item: Item) -> list[str]:
    problems = [] if item.details.get("rules") else ["has no rule"]
    if not trace.code_for(item.id):
        problems.append("is not used by any code")
    if trace.of_kind("choice") and not item.details.get("design"):
        problems.append("names no choice in the detailed design")
    return problems


def _check_rule(trace: Trace, item: Item) -> list[str]:
    problems = [] if item.details["scenarios"] else ["has no scenario"]
    if not (trace.code_for(item.id) or trace.users_of(item.id, "api")):
        problems.append("is not used by any code or API definition")
    definitions = trace.users_of(item.id, "api")
    places = [definition.details["place"] for definition in definitions]
    if places and item.details["place"] not in places:
        files = " or ".join(f"{place}.feature" for place in places)
        problems.append(f"belongs in {files}, the same place as its API definition")
    for kind, title, header in item.details["blocks"]:
        required = ("description",) if kind == "Scenario" else ()
        problems += _check_fields(title, header, required)
    return problems


def _check_fields(
    title: str, header: dict[str, Any], required: tuple[str, ...] = ()
) -> list[str]:
    """Refuse a missing or a misspelled field; notes are never required."""
    known = (*required, "notes", *REFERENCE_KEYS)
    missing = [f"{title}: needs {name}" for name in required if not header.get(name)]
    return missing + [
        f"{title}: use {', '.join(known)}, not {name}"
        for name in header
        if name not in known
    ]


def _check_example(trace: Trace, item: Item) -> list[str]:
    problems = [] if item.title else ["has no title"]
    if not item.references:
        problems.append("names no API definition")
    if "/" not in item.details["place"]:
        problems.append("is not in a folder for its category")
    differs = item.details["differs"]
    if differs and set(differs) != {"volume", "reason"}:
        problems.append("needs a volume and a reason in differs")
    return problems


def _check_test(trace: Trace, item: Item) -> list[str]:
    problems = [] if item.title else ["does not say what it is for"]
    if not item.references:
        problems.append("refers to no rule, API definition or key point")
    if not item.details["kind"]:
        problems.append("is not in a folder for one kind of test")
    for test in item.details["tests"]:
        place = f"line {test['line']}: {test['name']}"
        if not test["text"]:
            problems.append(f"{place}: does not explain what it does")
        problems += _check_fields(place, test["header"], ("given", "expect"))
    return problems


def _check_probe(trace: Trace, item: Item) -> list[str]:
    used = trace.code_for(item.id) or trace.users_of(item.id, "key point")
    problems = [] if used else ["is not used by a key point or by code"]
    if trace.of_kind("choice") and not trace.users_of(item.id, "choice"):
        problems.append("belongs to no choice in the detailed design")
    return problems


_CHECKS = {
    "key point": _check_key_point,
    "choice": choices.check,
    "api": _check_api,
    "rule": _check_rule,
    "example": _check_example,
    "test": _check_test,
    "probe": _check_probe,
}
