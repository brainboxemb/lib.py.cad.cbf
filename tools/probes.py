"""Run the probes and compare what a CAD program does with what we noted.

---
architecture: [ARCH-CHECK-01]
"""

import importlib
from pathlib import Path

from tools.areas import Area
from tools.trace.sources import Item, read_items


def run(area: Area, programs: list[str], word: str = "") -> tuple[int, list[str]]:
    """Return how many probes ran and the problems they found."""
    count, problems = 0, []
    for probe in _chosen(area, programs, word):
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


def _chosen(area: Area, programs: list[str], word: str) -> list[Item]:
    probes = [item for item in read_items(area) if item.kind == "probe"]
    return [
        probe
        for probe in probes
        if probe.details["program"] in programs and word in probe.id
    ]
