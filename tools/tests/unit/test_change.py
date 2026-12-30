"""A pull request names an agreed change, or says why it needs none.

---
architecture: [ARCH-CHANGE-01]
"""

import pytest

from tools.change import problem


@pytest.fixture
def changes(tmp_path):
    (tmp_path / "57-round-corner.md").write_text("", "utf-8")
    return tmp_path


@pytest.mark.parametrize(
    "body",
    [
        "Text.\r\n\r\nCloses #57\r\n",
        "This is part of #57.",
        "No issue: only a typing mistake",
        "**No issue:** a new release",
        "Closes #57. You can also write `Part of #5`.",
    ],
)
def test_a_change_or_a_reason_is_enough(body, changes):
    """Checks the ways to write it, also with the line ends of GitHub.

    ---
    given: a description with an issue that has a file, or with a reason.
    expect: nothing is missing.
    """
    assert problem(body, changes) == ""


@pytest.mark.parametrize(
    "body",
    [
        "",
        "Better corners, see #57.",
        "No issue:",
        "No issue: none",
        "<!-- Closes #57 -->",
        "Write `Closes #57`.",
        "```\nCloses #57\n```",
    ],
    ids=[
        "empty",
        "only a number",
        "no reason",
        "one word",
        "in a comment",
        "in code",
        "in a block",
    ],
)
def test_without_them_it_says_what_to_write(body, changes):
    """Checks that a pull request cannot skip the rule by accident.

    ---
    given: a description that does not really say it.
    expect: an example of every line that is accepted.
    """
    assert "Closes #57" in problem(body, changes)


def test_the_change_must_have_a_file(changes):
    """Checks that an issue alone is not enough, and that 5 is not 57.

    ---
    given: a description with one issue that has a file, and one that has none.
    expect: the name of the missing file.
    """
    text = problem("Closes #57 and closes #5", changes)

    assert text.startswith("This file is not there: docs/changes/5-*.md\n")
