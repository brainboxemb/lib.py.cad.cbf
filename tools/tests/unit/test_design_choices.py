"""Every function has a choice, and a new version of a program asks to look again.

---
architecture: [ARCH-TRACE-01]
"""

import pytest

from tools.areas import Area
from tools.trace import api_index, links, probe_index

CHOICE = """# Cutting

### DESIGN-CUT-01. Cut at `once`

| | |
| --- | --- |
| SolidCraft 1.5.0 | native |
| MitCAD, no probe | native |
| Choice | one cut |
| Shown by | [PROBE-CUT-01](../../probes/cut.py) |
"""
PROBE = '''"""Cut.

---
id: PROBE-CUT-01
question: Does it cut?
program: solidcraft
version: 1.5.0
conclusion: Yes.
---
"""
'''
API = """id: API-CUT
name: cut
code: cbf.cut
summary: Cut.
rules: []
design: [DESIGN-CUT-01]
"""


@pytest.fixture
def problems(tmp_path):
    """Write the files with one change, and return what the check says."""

    def read(name="", old="", new="", is_old_index=False):
        area = Area("library", tmp_path, tmp_path, python=("src",))
        texts = {
            "docs/design/cutting.md": CHOICE,
            "probes/cut.py": PROBE,
            "api/cut.yml": API,
        }
        for is_changed in (False, True):
            for place, text in texts.items():
                path = tmp_path / place
                path.parent.mkdir(parents=True, exist_ok=True)
                is_this = is_changed and place == name
                path.write_text(text.replace(old, new) if is_this else text, "utf-8")
            if not (is_changed and is_old_index):
                trace = links.read(area)
                index = probe_index.write(trace)
                (area.design / "probes.md").write_text(index, "utf-8")
                (area.api / "README.md").write_text(api_index.write(trace), "utf-8")
        return "\n".join(links.read(area).problems)

    return read


def test_a_complete_design_has_no_problems(problems):
    """Checks that a choice that fits its probe and its function is approved.

    ---
    given: a function, a choice and a probe that name each other.
    expect: nothing about the design, a version or the index.
    """
    found = problems()

    for word in ("DESIGN-CUT-01", "design", "probes.md"):
        assert word not in found


@pytest.mark.parametrize(
    ("name", "old", "new", "problem"),
    [
        ("api/cut.yml", "[DESIGN-CUT-01]", "[]", "API-CUT names no choice"),
        ("api/cut.yml", "[DESIGN-CUT-01]", "[]", "CUT-01 belongs to no function"),
        ("probes/cut.py", "1.5.0", "1.6.0", "is 1.6.0: look at the choice again"),
        ("docs/design/cutting.md", " 1.5.0", ", no probe", "without a probe, but"),
        ("docs/design/cutting.md", ", no probe", " 2.0", "is none: look at"),
        ("docs/design/cutting.md", "| SolidCraft 1.5.0 |", "", "says nothing about"),
        ("docs/design/cutting.md", "PROBE-CUT-01", "", "belongs to no choice"),
    ],
)
def test_a_gap_in_the_design_is_reported(problems, name, old, new, problem):
    """Checks that a function or a probe without a choice is noticed, and a choice that
    was tried with another version than its probe has now.

    ---
    given: the same files with one thing changed.
    expect: a problem that says what does not fit.
    """
    assert problem in problems(name, old, new)


def test_an_old_index_of_the_probes_is_reported(problems):
    """Checks that the index cannot say something else than the probes.

    ---
    given: a probe of which the question changed after the index was made.
    expect: a problem that says how to write the index again.
    """
    found = problems("probes/cut.py", "Does it", "Can it", is_old_index=True)

    assert "probes.md is out of date; write it with python -m tools.trace" in found


def test_the_index_links_to_the_choice(problems, tmp_path):
    """Checks that you can click from a probe to the choice that came from it.

    ---
    given: a choice with code in its heading.
    expect: the link that a browser makes of that heading.
    """
    problems()

    index = (tmp_path / "docs/design/probes.md").read_text("utf-8")
    assert "(cutting.md#design-cut-01-cut-at-once)" in index
