"""Connect everything that was read, and report what does not fit."""

import json
from collections import Counter
from dataclasses import dataclass
from typing import Any

from tools.areas import Area
from tools.trace import sources


@dataclass(frozen=True)
class Trace:
    """Everything in one part of the repository that has an id, and who refers to it."""

    items: dict[str, sources.Item]
    code: list[sources.Code]
    results: list[dict[str, Any]]
    problems: list[str]

    def code_for(self, item_id: str) -> list[sources.Code]:
        return [code for code in self.code if item_id in code.references]

    def key_points_for(self, item_id: str) -> list[sources.Item]:
        return [
            item
            for item in self.items.values()
            if item_id in item.details.get("proven_by", ())
        ]

    def results_for(self, rule_id: str) -> list[dict[str, Any]]:
        return [result for result in self.results if rule_id in result["rules"]]


def read(area: Area) -> Trace:
    """Read one part of the repository and check every reference."""
    found = [
        *sources.read_rules(area),
        *sources.read_key_points(area),
        *sources.read_probes(area),
    ]
    code = sources.read_code(area)
    items = {item.id: item for item in found}
    trace = Trace(items, code, _latest_results(area), [])
    trace.problems.extend(_problems(trace, found))
    return trace


def _latest_results(area: Area) -> list[dict[str, Any]]:
    """Return the last result of every scenario."""
    paths = area.results.glob("*.json")
    latest = {}
    for path in sorted(paths, key=lambda path: path.stat().st_mtime):
        for result in json.loads(path.read_text("utf-8")):
            latest[result["place"]] = result
    return list(latest.values())


def _problems(trace: Trace, found: list[sources.Item]) -> list[str]:
    problems = []
    for item_id, count in Counter(item.id for item in found).items():
        if count > 1:
            problems.append(f"{item_id} is defined {count} times")
    for code in trace.code:
        place = f"{code.path}:{code.line} {code.name}"
        for name in code.references:
            if name not in trace.items:
                problems.append(f"{place} refers to {name}, which does not exist")
        if code.public and not code.references:
            problems.append(f"{place} is public but refers to no rule")
    for item in trace.items.values():
        place = f"{item.path}:{item.line} {item.id}"
        problems.extend(f"{place} {text}" for text in _item_problems(trace, item))
    return problems


def _item_problems(trace: Trace, item: sources.Item) -> list[str]:
    if item.kind == "rule":
        problems = [] if item.details["scenarios"] else ["has no scenario"]
        if not trace.code_for(item.id):
            problems.append("is not used by any code")
        return problems
    if item.kind == "probe":
        used = trace.code_for(item.id) or trace.key_points_for(item.id)
        return [] if used else ["is not used by a key point or by code"]
    proof = item.details.get("proven_by") or ()
    problems = [] if proof else ["has no proof"]
    problems += [
        f"is proven by {name}, which does not exist"
        for name in proof
        if name not in trace.items
    ]
    if item.details.get("status") == "accepted" and not trace.code_for(item.id):
        problems.append("is accepted but not used by any code")
    return problems
