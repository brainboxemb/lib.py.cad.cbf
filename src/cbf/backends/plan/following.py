"""Tell whether the shape of a part can change in the CAD program.

---
architecture: [ARCH-PARAMETER-01, ARCH-CUT-01]
"""

from dataclasses import fields, is_dataclass
from typing import Any

from cbf.backends.plan.parts import Part
from cbf.ir.linked import Calculation


def can_change(*parts: Part) -> bool:
    """Tell whether a size in one of these parts follows a parameter.

    Another value can then split a solid that is whole now, or let a cut miss it.
    """
    return any(_follows(part) for part in parts)


def _follows(value: Any) -> bool:
    if isinstance(value, Calculation):
        return True
    if isinstance(value, tuple):
        return any(_follows(item) for item in value)
    if not is_dataclass(value):
        return False
    return any(_follows(getattr(value, field.name)) for field in fields(value))
