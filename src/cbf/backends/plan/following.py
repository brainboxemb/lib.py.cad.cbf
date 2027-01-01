"""Tell whether the shape of a part can change in the CAD program.

---
architecture: [ARCH-PARAMETER-01, ARCH-CUT-01]
"""

from dataclasses import fields, is_dataclass
from typing import Any

from cbf import ir
from cbf.backends.plan.parts import Combined, Part, Placed
from cbf.ir.linked import Calculation


def can_change(*parts: Part) -> bool:
    """Tell whether a size in one of these parts follows a parameter.

    Another value can then split a solid that is whole now, or let a cut miss it.
    """
    return any(_follows(part) for part in parts)


def is_plain_cut(part: Part) -> bool:
    """Tell whether a part is a cut with one basic shape, which nothing can change."""
    if not isinstance(part, Combined) or part.operation != "cut":
        return False
    return is_plain_tool(part.tools) and not can_change(part)


def is_plain_tool(tools: tuple[Part, ...]) -> bool:
    """Tell whether a program can cut directly with this: one basic shape.

    A 2D shape is cut on its sketch, and not in the program.
    """
    is_one = len(tools) == 1 and isinstance(tools[0], Placed)
    return is_one and not isinstance(tools[0].solid, ir.Flat)


def plain_cuts(part: Combined) -> list[Combined]:
    """Return the plain cuts that follow each other, with this one as the last.

    ---
    architecture: [ARCH-CUT-01]
    """
    cuts: list[Combined] = []
    while is_plain_cut(part):
        cuts.insert(0, part)
        part = part.base
    return cuts


def _follows(value: Any) -> bool:
    if isinstance(value, Calculation):
        return True
    if isinstance(value, tuple):
        return any(_follows(item) for item in value)
    if not is_dataclass(value):
        return False
    return any(_follows(getattr(value, field.name)) for field in fields(value))
