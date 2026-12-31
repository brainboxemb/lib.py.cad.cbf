"""Tell whether two numbers are the same, apart from how a computer rounds.

Everything that compares calculated numbers does it here, so that all of CBF has one
limit. How exactly a CAD program measures is something else, and has its own margin.

---
architecture: [ARCH-PARAMETER-01]
"""

ROUNDING = 1e-9
"""In mm, or as a part of 1. Numbers that differ less than this are the same."""


def same(first: float, second: float) -> bool:
    """Tell whether two numbers differ only by rounding, with the values of now."""
    return abs(first - second) < ROUNDING
