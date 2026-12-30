"""Check that a pull request names an agreed change, or says why it needs none.

`python -m tools.change` reads the description from the variable BODY. The workflow
Change runs this.

---
architecture: [ARCH-CHANGE-01]
"""

import os
import re
import sys
from pathlib import Path

from tools.areas import ROOT

CHANGES = ROOT / "docs" / "changes"
_NOT_TEXT = re.compile(r"<!--.*?-->|```.*?```|`[^`\n]*`", re.S)
"""Comments and code: GitHub closes no issue for those either."""

_ISSUE = re.compile(r"\b(?:closes|fixes|resolves|part of):? #(\d+)\b", re.I)
_REASON = re.compile(r"^\W*no issue:\W*(\w.*\s\w.*)$", re.I | re.M)
_HELP = """\
The description of the pull request needs one of these lines:
  Closes #57                       the change is described in docs/changes/57-*.md
  Part of #57                      the same, and the issue stays open
  No issue: only a typing mistake  with your own reason
See CONTRIBUTING.md, "Agree before you build"."""


def problem(body: str, changes: Path = CHANGES) -> str:
    """Say what is missing in a description; empty when nothing is."""
    text = _NOT_TEXT.sub("", body).replace("\r", "")
    numbers = list(dict.fromkeys(_ISSUE.findall(text)))
    missing = [number for number in numbers if not any(changes.glob(f"{number}-*.md"))]
    if missing:
        names = ", ".join(f"docs/changes/{number}-*.md" for number in missing)
        return f"This file is not there: {names}\n{_HELP}"
    return "" if numbers or _REASON.search(text) else _HELP


def main() -> int:
    text = problem(os.environ.get("BODY", ""))
    print(text or "The pull request names its change.")
    return 1 if text else 0


if __name__ == "__main__":
    sys.exit(main())
