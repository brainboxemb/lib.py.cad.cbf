"""A file or function that is larger than its level gives a warning.

---
architecture: [ARCH-COMPLEXITY-01]
"""

import pytest

from tools import check, complexity
from tools.areas import Area


@pytest.fixture
def area(tmp_path):
    (tmp_path / "src").mkdir()
    return Area("small", tmp_path, tmp_path, python=("src",))


def write(area, header="", lines=0, choices=0):
    """Write a file with one function, and as many lines and choices as asked.

    The lines come below the text at the top.
    """
    top = f'"""A file.\n\n---\n{header}\n"""\n' if header else '"""A file."""\n'
    text = "def f(x):\n" + "    if x: pass\n" * (choices - 1) + "    return x\n"
    text += "x = 1\n" * (lines - len(text.splitlines()))
    (area.root / "src" / "file.py").write_text(top + text, encoding="utf-8")


MEDIUM = "complexity: medium\nreason: One long list."


@pytest.mark.parametrize(
    ("header", "lines", "choices"),
    [("", 150, 6), (MEDIUM, 250, 10), ("complexity: high\nreason: A.", 400, 15)],
)
def test_a_file_at_the_limit_gives_no_warning(area, header, lines, choices):
    """Checks the limits of each level from below: a file that is exactly as large as
    allowed is still good.

    ---
    given: >-
      a file with exactly the lines and choices of its level, not counting the text at
      the top; no header is low.
    expect: no warning.
    """
    write(area, header, lines, choices)

    assert complexity.find(area) == []


@pytest.mark.parametrize(
    ("header", "lines", "choices", "warnings"),
    [
        ("", 151, 6, ["src/file.py: 151 lines, low is up to 150"]),
        ("", 150, 7, ["src/file.py:2: f makes 7 choices, low is up to 6"]),
        (MEDIUM, 251, 10, ["src/file.py: 251 lines, medium is up to 250"]),
    ],
)
def test_one_more_gives_a_warning(area, header, lines, choices, warnings):
    """Checks the limits of each level from above: one line or one choice more must give
    a warning.

    ---
    given: a file with one line or one choice more than its level allows.
    expect: one warning with the place, the size and the limit.
    """
    write(area, header, lines, choices)

    assert complexity.find(area) == warnings


@pytest.mark.parametrize(
    ("header", "warning"),
    [
        ("complexity: medium", "src/file.py: complexity medium needs a reason"),
        ("complexity: huge", "src/file.py: complexity is low, medium, high, not huge"),
    ],
)
def test_a_level_that_says_too_little_gives_a_warning(area, header, warning):
    """Checks that you cannot make a warning go away by only writing a higher level; it
    needs a reason, and must be a level that we know.

    ---
    given: a higher level without a reason, and a level that does not exist.
    expect: a warning that says what is wrong.
    """
    write(area, header)

    assert complexity.find(area) == [warning]


def test_a_warning_does_not_fail_the_check(area, capsys):
    """Checks that a file that is too long is only pointed out, because a long file can
    be right.

    ---
    given: check a file that is one line too long.
    expect: the check passes, and shows the warning.
    """
    write(area, lines=151)

    assert check.sizes(area)
    assert capsys.readouterr().out == (
        "small complexity: ok (1 warnings)\n"
        "  src/file.py: 151 lines, low is up to 150\n"
    )
