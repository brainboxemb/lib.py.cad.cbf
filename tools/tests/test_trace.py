"""The reference tool finds what does not fit."""

import pytest

from tools.areas import Area
from tools.trace import links, page

FEATURE = """Feature: Cut
  @CUT-01
  Rule: a - b removes b
    Scenario: One
      Given nothing
"""
POINT = """---
id: ARCH-CUT-01
title: Cut at once
status: accepted
proven_by: [PROBE-CUT-01, CUT-01]
---
"""
PROBE = '''"""Cut.

---
id: PROBE-CUT-01
question: Does it cut?
program: solidcraft
version: 1
conclusion: Yes.
---
"""
'''
CODE = '''def cut():
    """Cut.

    ---
    rules: [CUT-01]
    architecture: [ARCH-CUT-01]
    """
'''


@pytest.fixture
def repository(tmp_path):
    def write(**changes):
        files = {
            "features/cut.feature": FEATURE,
            "docs/cut.md": POINT,
            "probes/cut.py": PROBE,
            "src/cbf/frontend/cut.py": CODE,
        }
        for name, text in files.items():
            path = tmp_path / name
            path.parent.mkdir(parents=True, exist_ok=True)
            old, new = changes.get(path.suffix[1:], ("", ""))
            path.write_text(text.replace(old, new) if old else text, "utf-8")
        return Area("library", tmp_path, tmp_path, code=("src", "tests"))

    return write


def test_a_complete_repository_has_no_problems(repository, tmp_path):
    trace = links.read(repository())

    assert trace.problems == []
    page.write(trace, tmp_path / "trace.html")
    text = (tmp_path / "trace.html").read_text("utf-8")
    assert "<a href='#PROBE-CUT-01'>" in text


@pytest.mark.parametrize(
    ("changes", "problem"),
    [
        ({"py": ("rules: [CUT-01]", "rules: [CUT-09]")}, "CUT-09, which does not"),
        ({"py": ("    ---\n", "")}, "is public but refers to no rule"),
        ({"feature": ("    Scenario: One\n", "")}, "has no scenario"),
        ({"md": ("[PROBE-CUT-01, CUT-01]", "[]")}, "has no proof"),
        ({"md": ("PROBE-CUT-01, ", "")}, "is not used by a key point or by code"),
        ({"md": ("CUT-01]", "CUT-07]")}, "proven by CUT-07, which does not exist"),
    ],
)
def test_a_gap_is_reported(repository, changes, problem):
    assert any(problem in text for text in links.read(repository(**changes)).problems)
