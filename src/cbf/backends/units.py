"""Turn the numbers of a model into millimeters.

A model has no unit. The backend knows which one is meant, and both CAD programs can be
given millimeters. So everything after this step is in millimeters.

---
architecture: [ARCH-UNITS-01]
"""

from dataclasses import fields, is_dataclass, replace
from typing import Any, get_args, get_origin

from cbf import ir
from cbf.errors import NotSupportedError
from cbf.ir.linked import in_millimeters
from cbf.ir.values import Length, Point, Vector

MILLIMETERS = {"mm": 1.0, "cm": 10.0, "m": 1000.0, "in": 25.4, "ft": 304.8}
"""How long each unit is. SolidCraft and MitCAD use the same names."""


def millimeters_in(units: str) -> float:
    """Return how many millimeters one unit is."""
    if units not in MILLIMETERS:
        raise NotSupportedError(
            f"units must be {', '.join(MILLIMETERS)}, got {units!r}."
        )
    return MILLIMETERS[units]


def scale(node: ir.Node, factor: float) -> ir.Node:
    """Return the same model with every length multiplied.

    The type of a field tells what it holds. So a new node works without a change here,
    as long as its lengths are a Length, a Point or a Vector.

    ---
    rules: [UNITS-01]
    """
    return _scale(node, factor)


def _scale(value: Any, factor: float) -> Any:
    """Look for lengths in a node, and in what it is made of."""
    if isinstance(value, tuple):
        return tuple(_scale(item, factor) for item in value)
    if not is_dataclass(value):
        return in_millimeters(value, factor, is_length=False)
    changed = {
        field.name: _scale_field(getattr(value, field.name), field.type, factor)
        for field in fields(value)
    }
    return replace(value, **changed)


def _scale_field(value: Any, kind: Any, factor: float) -> Any:
    kinds = get_args(kind) or (kind,)
    if get_origin(kind) is tuple and Ellipsis in kinds:
        return tuple(_scale_field(item, kinds[0], factor) for item in value)
    if value is not None and Length in kinds:
        return in_millimeters(value, factor, is_length=True)
    if value is not None and (Point in kinds or Vector in kinds):
        return tuple(in_millimeters(item, factor, is_length=True) for item in value)
    return _scale(value, factor)
