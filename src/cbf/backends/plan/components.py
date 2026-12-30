"""Find which components are the same part, and where each of them is.

---
architecture: [ARCH-COMPONENT-01, ARCH-PLAN-01]
"""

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
    return _arrange(node, Frame(), {})


def _arrange(
    node: ir.Node, frame: Frame, known: dict[str, Definition]
) -> Part | Placement:
    match node:
        case ir.Move(child, offset):
            return _arrange(child, frame.moved(offset), known)
        case ir.Rotate(child, angles, pivot):
            return _arrange(child, frame.rotated(angles, pivot), known)
        case ir.Component(name, children, source):
            parts = tuple(_arrange(child, Frame(), known) for child in children)
            made = Definition(name, parts, source)
            return Placement(_same(made, known.setdefault(name, made)), frame)
    return refuse_alone(place(node, frame))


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
