"""The report of the times shows where a check spent them.

---
architecture: [ARCH-TIME-01]
"""

import json
from dataclasses import replace

import pytest

from tools import times
from tools.areas import LIBRARY


@pytest.fixture
def area(tmp_path):
    return replace(LIBRARY, root=tmp_path)


def _model(place, seconds, remembered=False):
    return {"place": place, "seconds": seconds, "remembered": remembered}


def test_the_report_has_checks_and_the_slowest_models(area):
    """Checks that the report says what took long, with the slowest model first, and how
    much was really built.

    ---
    given: >-
      one check, and four models: one from the memory, and one that took almost no time.
    expect: the check, the two other models from slow to fast, and the counts.
    """
    times.write_parts(area, {"measure": 12.34})
    models = [_model("a:1 A", 0.5), _model("b:2 B | C", 4), _model("c:3", 0, True)]
    models.append(_model("d:4", 0.02))
    path = times.folder(area) / "MitCad.json"
    path.write_text(json.dumps(models), encoding="utf-8")

    text = times.report(area)

    assert "| measure | 12.3 |" in text
    assert "3 models built, 1 the same as before" in text
    assert "| b:2 B / C | 4.0 |\n| a:1 A | 0.5 |" in text
    assert "c:3" not in text
    assert "d:4" not in text
    assert times.built(area) == ", 3 of 4 models built"


def test_a_check_without_times_still_has_a_report(area):
    """Checks that the report does not fail when the check itself never started.

    ---
    given: a folder without times.
    expect: only the title.
    """
    assert times.report(area) == "## Times: library\n"


def test_the_steps_are_those_of_this_job():
    """Checks that the steps of the other jobs of a run do not get into the report.

    ---
    given: >-
      two jobs that are busy on other runners; ours has one finished step and one that
      goes on.
    expect: only the finished step of our runner, with its seconds.
    """
    done = {
        "name": "Pull",
        "started_at": "2026-12-29T16:00:13Z",
        "completed_at": "2026-12-29T16:01:02Z",
    }
    busy = {"name": "Report", "started_at": "2026-12-29T16:01:02Z"}
    jobs = [
        {
            "runner_name": name,
            "status": "in_progress",
            "steps": [done, {**busy, "completed_at": None}],
        }
        for name in ("ours", "other")
    ]

    assert times.steps_of(jobs, "ours") == [("Pull", 49)]
