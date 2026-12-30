"""Find which components are the same part, and where each of them is.

---
architecture: [ARCH-COMPONENT-01, ARCH-MATERIAL-01, ARCH-PLAN-01]
"""

from collections.abc import Iterable
from dataclasses import dataclass, field

from cbf import ir
from cbf.backends.plan.openings import refuse_alone
from cbf.backends.plan.parts import Part
from cbf.backends.plan.place import place
from cbf.errors import InvalidModelError
from cbf.ir import Frame, Source


@dataclass(frozen=True)
class Definition:
    """One part of the design, around its own origin. Its name is unique."""

    name: str
    parts: tuple["Part | Placement", ...]
    color: str | None
    """For its own solids, and not for the components in it."""
    material: ir.Material | None
    source: Source = field(compare=False)


@dataclass(frozen=True)
class Placement:
    """One place where a part is, in the component around it."""

    definition: Definition
    frame: Frame


def arrange(node: ir.Node) -> Part | Placement:
    """Place every solid in its own component, and every component in the one around it.

    A model without components is one solid.
    """
    known: dict[str, Definition] = {}
    arranged = _arrange(node, Frame(), known)
    _refuse_two_materials(known.values())
    return arranged


def _arrange(
    node: ir.Node, frame: Frame, known: dict[str, Definition]
) -> Part | Placement:
    match node:
        case ir.Move(child, offset):
            return _arrange(child, frame.moved(offset), known)
        case ir.Rotate(child, angles, pivot):
            return _arrange(child, frame.rotated(angles, pivot), known)
        case ir.Component(name, children, color, material, source):
            parts = tuple(_arrange(child, Frame(), known) for child in children)
            made = Definition(name, parts, color, material, source)
            return Placement(_same(made, known.setdefault(name, made)), frame)
    return refuse_alone(place(node, frame))


def _refuse_two_materials(definitions: Iterable[Definition]) -> None:
    """Refuse two materials that a CAD program cannot tell apart by their names.

    ---
    rules: [COMPONENT-09]
    probes: [PROBE-MATERIAL-01, PROBE-MATERIAL-02]
    """
    known: dict[str, Definition] = {}
    for made in definitions:
        if made.material:
            first = known.setdefault(made.material.name.casefold(), made)
            if first.material != made.material:
                raise InvalidModelError(
                    f"{made.source}: The material {made.material.describe()} differs "
                    f"from {first.material.describe()} of {first.source}. Give one of "
                    "them another name."
                )


def _same(made: Definition, first: Definition) -> Definition:
    """Return the first part with this name, and refuse another part.

    ---
    rules: [COMPONENT-02]
    """
    if made != first:
        raise InvalidModelError(
            f"{made.source}: This component {made.name!r} differs from the one of "
            f"{first.source}. Give one of them another name."
        )
    return first
