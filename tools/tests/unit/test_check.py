"""check.py keeps the sides apart and reports briefly; nothing is started here.

---
architecture: [ARCH-CHECK-01]
complexity: medium
reason: A list of separate tests, each easy to follow.
"""

import json
import subprocess
from dataclasses import replace
from pathlib import Path

import pytest

from tools import check


@pytest.fixture
def started(tmp_path, monkeypatch):
    """Record what would be started, and let behave report one failed scenario."""
    commands = []

    def call(area, log, module, *arguments):
        commands.append((area.name, module, arguments))
        if module == "behave":
            result = {
                "place": "cut.feature:3",
                "scenario": "Cut",
                "step": "it fits",
                "problem": "expected 1, got 2",
                "cad": False,
                "passed": False,
            }
            path = Path(arguments[arguments.index("-o") + 1])
            path.write_text(json.dumps([result]), encoding="utf-8")
        code = 1 if module == "behave" else 0
        return subprocess.CompletedProcess([], code, stdout="3 passed")

    areas = {name: replace(area, root=tmp_path) for name, area in check.AREAS.items()}
    monkeypatch.setattr(check, "AREAS", areas)
    monkeypatch.setattr(check, "_call", call)
    monkeypatch.setattr(check, "trace", lambda area: True)
    monkeypatch.setattr(check, "sizes", lambda area: True)
    return commands


@pytest.mark.parametrize("name", ["library", "runner", "tools"])
def test_one_side_starts_only_its_own_tests(started, name):
    """Checks that you can test the library, the runner or the tools without starting
    the tests of the other two.

    ---
    given: check the unit tests of one side.
    expect: one run of pytest, in the unit folder of that side.
    """
    assert check.main([name, "unit"]) == 0

    ((area, module, arguments),) = started
    assert (area, module) == (name, "pytest")
    assert arguments[-1] == str(check.AREAS[name].tests / "unit")


def test_a_part_that_a_side_does_not_have_is_left_out(started):
    """Checks that a check of everything goes on when one of the three does not have the
    part that you ask for.

    ---
    given: check the rules of everything; the runner has no rules.
    expect: the scenarios of the library and the tools, and nothing for the runner.
    """
    check.main(["all", "rules"])

    assert [area for area, _, _ in started] == ["library", "tools"]


def test_only_the_library_is_measured(started):
    """Checks that a CAD program is used only for the library, also when everything is
    checked.

    ---
    given: check everything with MitCAD.
    expect: one measuring run, for the library only.
    """
    check.main(["--cad", "mitcad"])

    measured = [area for area, _, arguments in started if "cad=mitcad" in arguments]
    assert measured == ["library"]


@pytest.mark.parametrize(
    ("arguments", "tags"),
    [
        (["rules"], ["not @open", "not @cad"]),
        (["measure", "--cad", "mitcad"], ["@cad"]),
        (["measure", "--cad", "mitcad", "--new"], ["not @full", "@cad"]),
        (["rule", "CUT-01"], ["@CUT-01", "not @open", "not @cad"]),
        (["rule", "CUT-01", "--cad", "mitcad"], ["@CUT-01", "not @open"]),
        (["open", "--cad", "mitcad"], ["@open"]),
    ],
)
def test_scenarios_are_chosen_by_their_tags(started, arguments, tags):
    """Checks which scenarios run for a request: those without a CAD program, those with
    one, everything for one rule, or those for a program that is open.

    ---
    given: >-
      check rules, measurements, one rule and an open program, with and without a CAD
      program.
    expect: >-
      measurements only run with a CAD program, and one rule runs all it can. A scenario
      for an open program runs only when it is asked for by name. A slow one does not
      run when only new models are measured.
    """
    check.main(["library", *arguments])

    ((_, _, options),) = started
    found = [text for text in options if text.startswith("--tags=")]
    assert found == [f"--tags={tag}" for tag in tags]


def test_a_failed_scenario_shows_what_was_expected(started, capsys):
    """Checks that the report of a failure is short, but enough to understand what went
    wrong.

    ---
    given: check the rules while one scenario fails.
    expect: code 1, and only the place, the step, and the expected and actual value.
    """
    assert check.main(["library", "rules"]) == 1

    assert capsys.readouterr().out == (
        "library rules: FAILED\n"
        "  cut.feature:3 Cut\n"
        "    it fits\n"
        "    expected 1, got 2\n"
    )


@pytest.mark.parametrize(
    "arguments",
    [
        ["all", "rule", "CUT-01"],
        ["library", "rule"],
        ["library", "unit", "CUT-01"],
        ["library", "probe", "EDGE"],
        ["library", "measure"],
        ["library", "rules", "--new"],
        ["tools", "--cad", "all"],
        ["tools", "examples"],
        ["runner", "--cad", "all"],
        ["runner", "rules"],
    ],
)
def test_a_request_that_makes_no_sense_is_refused(started, arguments):
    """Checks that a wrong command is refused at once, instead of running something else
    than you meant.

    ---
    given: requests with a missing or useless part, name or CAD program.
    expect: the command refuses them and starts nothing.
    """
    with pytest.raises(SystemExit):
        check.main(arguments)

    assert started == []
