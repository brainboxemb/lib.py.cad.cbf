"""Read the newest version and its text from the changelog.

---
architecture: [ARCH-RELEASE-01]
"""

import re
from dataclasses import dataclass

_VERSION = re.compile(r"(\d+\.\d+\.\d+) - \d{4}-\d{2}-\d{2}")


@dataclass(frozen=True)
class Version:
    """A version in the changelog, and what is new in it."""

    number: str
    notes: str


def newest(changelog: str) -> Version | None:
    """The first version below Unreleased, or None when there is no version yet."""
    parts = re.split(r"^## (.+)\n", changelog, flags=re.MULTILINE)
    titles, texts = parts[1::2], parts[2::2]
    if not titles or titles[0] != "Unreleased":
        raise ValueError("CHANGELOG.md: the first ## must be Unreleased")
    versions = []
    for title, text in zip(titles[1:], texts[1:], strict=True):
        if not (found := _VERSION.fullmatch(title)):
            raise ValueError(
                f"CHANGELOG.md: write '## {title}' as '## 0.1.0 - 2026-12-30'"
            )
        versions.append(Version(found[1], text.strip()))
    return versions[0] if versions else None
