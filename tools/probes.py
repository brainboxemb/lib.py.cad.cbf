"""Run the probes and compare what a CAD program does with what we noted."""

import importlib
from pathlib import Path

from tools.areas import Area
from tools.trace.sources import read_items


def run(area: Area, programs: list[str], word: str = "") -> tuple[int, list[str]]:
    """Return how many probes ran and the problems they found."""
    count, problems = 0, []
    for probe in read_items(area):
        if probe.kind != "probe":
            continue
        if probe.details["program"] not in programs or word not in probe.id:
            continue
        count += 1
        module = importlib.import_module(f"probes.{Path(probe.path).stem}")
        try:
            actual = module.observe()
        except Exception as error:  # A probe may fail in any way; report and go on.
            problems.append(f"{probe.id} {probe.path}: {error}")
            continue
        for name, expected in module.EXPECTED.items():
            if actual.get(name) != expected:
                problems.append(
                    f"{probe.id} {name}: noted {expected}, now {actual.get(name)}"
                )
    return count, problems
