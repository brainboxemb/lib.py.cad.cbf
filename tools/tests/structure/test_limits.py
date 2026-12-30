"""Whoever writes a model can find every limit that the design documents know.

---
architecture: [ARCH-CHANGE-01]
"""

import re

from tools.areas import LIBRARY

LIMITS = LIBRARY.docs / "guide" / "limits.md"
ISSUE = re.compile(r"\[#(\d+)\]\(https://github\.com/[\w./-]+/issues/\1\)")


def test_every_later_in_the_design_is_a_known_limit():
    """Checks that a limit is not only a remark in a design document.

    ---
    given: every row "Later" in docs/design.
    expect: it has an issue, and that issue is in the page with limits.
    """
    known = set(ISSUE.findall(LIMITS.read_text("utf-8")))
    rows = [
        f"{path.name}: {line}"
        for path in sorted(LIBRARY.design.glob("*.md"))
        for line in path.read_text("utf-8").splitlines()
        if line.startswith("| Later |")
    ]

    assert rows
    assert [row for row in rows if not known.intersection(ISSUE.findall(row))] == []


def test_every_limit_has_an_issue():
    """Checks that someone who needs a limit solved has a place to say so.

    ---
    given: every row of a table in the page with limits.
    expect: it ends with the link to an issue.
    """
    lines = LIMITS.read_text("utf-8").splitlines()
    rows = [line for line in lines if line.startswith("|")]
    heads = [line for line in rows if line.endswith("| Issue |") or "---" in line]

    assert [row for row in rows if row not in heads and not ISSUE.search(row)] == []
