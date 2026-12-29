"""Let behave write the result of every scenario to a JSON file.

---
architecture: [ARCH-CHECK-01]
"""

import json

from behave.formatter.base import Formatter

_MISSING = ("undefined", "pending")
_CHOOSE = ("cad", "open", "full")
"""Tags that say when a scenario runs; all others are rules."""
_NOT_RUN = ("skipped", "untested")


class Results(Formatter):
    """Keep what check.py and the reference page need of a run."""

    name = "results"
    description = "The result of every scenario"

    def __init__(self, stream_opener, config):
        super().__init__(stream_opener, config)
        self._features = []

    def feature(self, feature):
        self._features.append(feature)

    def close(self):
        results = [
            _result(scenario)
            for feature in self._features
            for scenario in feature.walk_scenarios()
            if scenario.status.name not in _NOT_RUN
        ]
        self.open().write(json.dumps(results, indent=1))
        self.close_stream()


def _result(scenario):
    problem = next((step for step in scenario.steps if step.exception), None)
    missing = [step.name for step in scenario.steps if step.status.name in _MISSING]
    return {
        "rules": sorted(tag for tag in scenario.effective_tags if tag not in _CHOOSE),
        "scenario": scenario.name,
        "place": str(scenario.location),
        "cad": "cad" in scenario.effective_tags,
        "passed": scenario.status.name == "passed",
        "step": problem.name if problem else ", ".join(missing),
        "problem": str(problem.exception) if problem else "",
    }
