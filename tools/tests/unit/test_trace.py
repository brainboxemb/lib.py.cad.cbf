"""The reference tool finds what does not fit.

---
architecture: [ARCH-TRACE-01]
complexity: medium
reason: The files of the example take a third of it.
"""

import pytest

from tools.areas import Area
from tools.trace import links, page

FEATURE = """Feature: Cut
  @CUT-01
  Rule: a - b removes b
    Scenario: One
      # ---
      # description: Checks that a hole is there.
      # ---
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
TEST = '''"""A cut is one cut.

---
rules: [CUT-01]
"""


def test_it_is_one_cut():
    """Checks that a cut is not split.

    ---
    given: a - b
    expect: one cut
    """
'''
API = """id: API-CUT
name: cut
code: cbf.cut
summary: Cut.
rules: [CUT-01]
"""
EXAMPLE = '"""A cut plate.\n\n---\napi: [API-CUT]\n"""\n'
CODE = '''"""Cut shapes.

---
architecture: [ARCH-CUT-01]
"""


def cut():
    """Cut.

    ---
    api: [API-CUT]
    architecture: [ARCH-CUT-01]
    """
'''


@pytest.fixture
def repository(tmp_path):
    def write(changes):
        files = {
            "features/cut.feature": FEATURE,
            "docs/cut.md": POINT,
            "docs/all.md": "- [Cutting](cut.md#cut): at once\n",
            "probes/cut.py": PROBE,
            "src/cbf/cut.py": CODE,
            "api/cut.yml": API,
            "tests/unit/test_cut.py": TEST,
            "examples/solid/plate.py": EXAMPLE,
        }
        for name, text in files.items():
            path = tmp_path / name
            path.parent.mkdir(parents=True, exist_ok=True)
            old, new = changes.get(name, ("", ""))
            path.write_text(text.replace(old, new) if old else text, "utf-8")
        return Area(
            "library", tmp_path, tmp_path, python=("src",), overview="docs/all.md"
        )

    return write


def test_a_complete_repository_has_no_problems(repository, tmp_path):
    """Checks that the reference check approves a repository in which everything is
    right, and that its page has working links.

    ---
    given: a small repository in which every reference is right.
    expect: >-
      no problems, and a page in which you can click from the key point to its probe.
    """
    trace = links.read(repository({}))

    assert trace.problems == []
    page.write(trace, tmp_path / "trace.html")
    text = (tmp_path / "trace.html").read_text("utf-8")
    assert "<a href='#PROBE-CUT-01'>" in text


@pytest.mark.parametrize(
    ("name", "old", "new", "problem"),
    [
        ("src/cbf/cut.py", "API-CUT", "API-NO", "refers to API-NO, which does not"),
        ("src/cbf/cut.py", "api: [API-CUT]", "", "API-CUT is not used by any code"),
        ("src/cbf/cut.py", "[ARCH-CUT-01]", "[]", "accepted but not used by any"),
        ("src/cbf/cut.py", "Cut shapes.", "", "cut.py does not say what it is for"),
        ("src/cbf/cut.py", "[ARCH-CUT-01]", "[]", "cut.py has no header"),
        ("api/cut.yml", "[CUT-01]", "[]", "API-CUT has no rule"),
        ("api/cut.yml", "[CUT-01]", "[]", "CUT-01 is not used by any code or API"),
        ("features/cut.feature", "Scenario: One", "One", "has no scenario"),
        ("features/cut.feature", "description:", "about:", "One: needs description"),
        (
            "features/cut.feature",
            "description:",
            "about:",
            "One: use description, notes",
        ),
        ("docs/cut.md", "[PROBE-CUT-01, CUT-01]", "[]", "has no proof"),
        ("docs/cut.md", "PROBE-CUT-01, ", "", "not used by a key point or by code"),
        ("docs/cut.md", "CUT-01]", "CUT-07]", "refers to CUT-07, which does not"),
        ("docs/all.md", "(cut.md#cut)", "", "ARCH-CUT-01 has no link in docs/all.md"),
        ("examples/solid/plate.py", "A cut plate.", "", "has no title"),
        ("examples/solid/plate.py", "[API-CUT]", "[]", "names no API"),
        ("tests/unit/test_cut.py", "A cut is one cut.", "", "does not say what"),
        ("tests/unit/test_cut.py", "[CUT-01]", "[]", "refers to no rule"),
        (
            "tests/unit/test_cut.py",
            "Checks that a cut is not split.",
            "",
            "does not expl",
        ),
        (
            "tests/unit/test_cut.py",
            "    expect: one cut\n",
            "",
            "one_cut: needs expect",
        ),
    ],
)
def test_a_gap_is_reported(repository, name, old, new, problem):
    """Checks for every kind of file that the reference check notices it when something
    is missing or refers to nothing. Each case breaks one thing.

    ---
    given: the same repository with one reference or text broken or left out.
    expect: a problem that says what is missing.
    """
    changes = {name: (old, new)}
    assert any(problem in text for text in links.read(repository(changes)).problems)


def test_a_rule_in_another_place_than_its_api_is_reported(repository):
    """Checks that features/ keeps the same folders as api/, so that you can find the
    rules of a function.

    ---
    given: a rule in features/other.feature, while its API is api/cut.yml.
    expect: a problem that says the rule belongs in cut.feature.
    """
    area = repository({})
    (area.features / "cut.feature").rename(area.features / "other.feature")

    problems = links.read(area).problems

    assert any("CUT-01 belongs in cut.feature" in text for text in problems)


def test_an_example_outside_a_category_is_reported(repository):
    """Checks that every example has a category, because the page groups the examples by
    folder.

    ---
    given: an example directly in examples/.
    expect: a problem that says it is not in a folder for its category.
    """
    area = repository({})
    (area.examples / "loose.py").write_text(EXAMPLE, encoding="utf-8")

    problems = links.read(area).problems

    assert any("not in a folder for its category" in text for text in problems)


def test_a_test_outside_the_folders_is_reported(repository):
    """Checks that every test is in a folder that says what kind of test it is.

    ---
    given: a test file directly in tests/.
    expect: a problem that says it is not in a folder for one kind of test.
    """
    area = repository({})
    (area.tests / "test_loose.py").write_text(TEST, encoding="utf-8")

    problems = links.read(area).problems

    assert any("not in a folder for one kind" in text for text in problems)


@pytest.mark.parametrize(
    ("text", "problems"),
    [
        ('"""Shapes."""\n\nfrom cbf.cut import cut\n\n__all__ = ["cut"]\n', []),
        ("from cbf.cut import cut\n", ["does not say what it is for"]),
        ('"""Shapes."""\n\nSHAPES = {}\n', ["has no header that refers to"]),
    ],
)
def test_a_file_that_only_passes_on_names_needs_no_header(repository, text, problems):
    """Checks which files must have a header: those with code of their own, and not
    those that only import.

    ---
    given: >-
      an __init__.py with only imports, with and without a text, and one that also holds
      a dictionary.
    expect: every file needs a text, and only the one with a dictionary needs a header.
    """
    area = repository({})
    (area.root / "src" / "cbf" / "__init__.py").write_text(text, encoding="utf-8")

    found = links.read(area).problems

    assert all(
        f"src/cbf/__init__.py {new}" in old
        for new, old in zip(problems, found, strict=True)
    )
