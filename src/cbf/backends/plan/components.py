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
    names = _Names()
    arranged = _arrange(node, Frame(), names)
    if names.shared:
        names = _Names(names.shared)
        arranged = _arrange(node, Frame(), names)
        names.refuse_shared()
    _refuse_two_materials(names.known.values())
    return arranged


class _Names:
    """Which part has which name.

    A size that follows a parameter is not in the name of a part. Only when two
    different parts get the same name by that, they are arranged again with those sizes.

    ---
    rules: [COMPONENT-02, COMPONENT-13]
    """

    def __init__(self, linked: Iterable[str] = ()) -> None:
        self.known: dict[str, Definition] = {}
        self.shared: dict[str, tuple[Definition, Definition]] = {}
        """The names of two different parts, with the first two of them."""
        self._linked = frozenset(linked)

    def name(self, node: ir.Component) -> str:
        """Return the name of a part in the CAD program."""
        if node.linked_name and node.name in self._linked:
            return ir.component_name(node.linked_name)
        return node.name

    def same(self, made: Definition) -> Definition:
        """Return the first part with this name, and remember when it is another one."""
        first = self.known.setdefault(made.name, made)
        if made != first:
            self.shared.setdefault(made.name, (made, first))
        return first

    def refuse_shared(self) -> None:
        """Refuse two different parts with one name."""
        for made, first in self.shared.values():
            raise InvalidModelError(
                f"{made.source}: This component {made.name!r} differs from the one of "
                f"{first.source}. Give one of them another name."
            )


def _arrange(node: ir.Node, frame: Frame, names: _Names) -> Part | Placement:
    match node:
        case ir.Move(child, offset):
            return _arrange(child, frame.moved(offset), names)
        case ir.Rotate(child, angles, pivot):
            return _arrange(child, frame.rotated(angles, pivot), names)
        case ir.Component(_, children, color, material, _, source):
            parts = tuple(_arrange(child, Frame(), names) for child in children)
            made = Definition(names.name(node), parts, color, material, source)
            return Placement(names.same(made), frame)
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
