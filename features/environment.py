"""Choose the CAD programs and keep the result of every scenario.

Without `-D cad=...` the scenarios tagged @cad are left out.
"""

import json
from pathlib import Path

from cbf.backends import BACKENDS

_MISSING = ("undefined", "pending")


def before_all(context):
    names = context.config.userdata.get("cad", "")
    context.backends = [BACKENDS[name] for name in names.split(",") if name]
    context.results = []


def before_scenario(context, scenario):
    if "cad" in scenario.effective_tags and not context.backends:
        scenario.skip("needs a CAD program")


def after_scenario(context, scenario):
    if scenario.status.name == "skipped":
        return
    problem = next((step for step in scenario.steps if step.exception), None)
    undefined = [step.name for step in scenario.steps if step.status.name in _MISSING]
    context.results.append(
        {
            "rules": sorted(tag for tag in scenario.effective_tags if tag != "cad"),
            "scenario": scenario.name,
            "place": str(scenario.location),
            "cad": "cad" in scenario.effective_tags,
            "passed": scenario.status.name == "passed",
            "step": problem.name if problem else ", ".join(undefined),
            "problem": str(problem.exception) if problem else "",
        }
    )


def after_all(context):
    path = context.config.userdata.get("results")
    if path:
        text = json.dumps(context.results, indent=1)
        Path(path).write_text(text, encoding="utf-8")
