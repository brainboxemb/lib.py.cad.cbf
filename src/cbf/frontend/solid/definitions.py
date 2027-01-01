"""A step that an author defines first, and adds to a solid with +.

The definition is also the name of the step, so a pattern or a mirror can repeat it.

---
architecture: [ARCH-STEP-01]
"""

from collections.abc import Sequence
from typing import TYPE_CHECKING, NoReturn

from cbf import ir
from cbf.errors import InvalidModelError
from cbf.frontend.solid.face import Face
from cbf.frontend.solid.this import FaceOfThis

if TYPE_CHECKING:
    from cbf.frontend.solid.edges import Edges
    from cbf.frontend.solid.holes import (
        Counterbore,
        Countersink,
        DrillPoint,
        Point,
        Thread,
    )
    from cbf.frontend.solid.solid import Solid


class Definition:
    """A step without a solid. It remembers the steps that were made of it."""

    def __init__(self) -> None:
        self._made: list[ir.Node] = []

    def add_to(self, solid: "Solid") -> "Solid":
        """Do this step on a solid, and return the solid after it.

        ---
        rules: [STEP-01, STEP-02]
        """
        if self.find_in(solid.node) is not None:
            name = type(self).__name__
            raise InvalidModelError(
                f"This {name} is a step of this solid already, and then its name would "
                f"mean two steps. Make a second {name}."
            )
        made = self._do(solid)
        self._made.append(made.node)
        return made

    def _do(self, solid: "Solid") -> "Solid":
        """Call the method of the solid that does the same."""
        raise NotImplementedError

    def find_in(self, node: ir.Node) -> ir.Node | None:
        """Return the step that this became in a solid, as it is called there now."""
        if any(node is one for one in self._made):
            return node
        match node:
            case ir.Cut(one, other) | ir.Join(one, other) | ir.Intersect(one, other):
                return self.find_in(one) or self.find_in(other)
        child = getattr(node, "child", None)
        return self.find_in(child) if child else None

    def __add__(self, other: object) -> NoReturn:
        """Explain that a step needs a solid.

        ---
        rules: [STEP-02]
        """
        name = type(self).__name__
        raise InvalidModelError(
            f"A {name} is a step, and needs a solid before it, as in "
            f"plate + {name.lower()}."
        )


class Hole(Definition):
    """One or more equal holes, as a step that you define first.

    ---
    api: [API-HOLE-STEP]
    architecture: [ARCH-STEP-01, ARCH-HOLE-01]
    """

    def __init__(
        self,
        face: "Face | FaceOfThis",
        thread: "Thread | None" = None,
        *,
        d: float | None = None,
        at: "Point | Sequence[Point]" = (0, 0),
        depth: float | None = None,
        head: "Countersink | Counterbore | None" = None,
        bottom: "DrillPoint | None" = None,
    ) -> None:
        super().__init__()
        self._way = (face, thread)
        self._sizes = {"d": d, "at": at, "depth": depth, "head": head, "bottom": bottom}

    def _do(self, solid: "Solid") -> "Solid":
        return solid.hole(*self._way, **self._sizes)

    @property
    def side(self) -> FaceOfThis:
        """The round wall of every hole, with its head.

        ---
        rules: [STEP-03]
        """
        return FaceOfThis(self._wall, "hole.side")

    def _wall(self, solid: "Solid") -> Face:
        step = _called(solid.node, self)
        if step is None:
            raise InvalidModelError(
                "hole.side is a face of a hole that is not in this solid. Add the hole "
                "first, as in plate + hole."
            )
        return Face(ir.Face(step, "side"), None)


class Fillet(Definition):
    """Round edges, as a step that you define first.

    ---
    api: [API-FILLET-STEP]
    architecture: [ARCH-STEP-01, ARCH-EDGE-01]
    """

    def __init__(
        self, radius: float, *edges: "Edges", tangent_chain: bool = False
    ) -> None:
        super().__init__()
        self._way = (radius, *edges)
        self._chain = tangent_chain

    def _do(self, solid: "Solid") -> "Solid":
        return solid.fillet(*self._way, tangent_chain=self._chain)


class Chamfer(Definition):
    """Cut off edges, as a step that you define first.

    ---
    api: [API-CHAMFER-STEP]
    architecture: [ARCH-STEP-01, ARCH-EDGE-01]
    """

    def __init__(
        self, distance: float, *edges: "Edges", tangent_chain: bool = False
    ) -> None:
        super().__init__()
        self._way = (distance, *edges)
        self._chain = tangent_chain

    def _do(self, solid: "Solid") -> "Solid":
        return solid.chamfer(*self._way, tangent_chain=self._chain)


def _called(node: ir.Node, hole: Hole) -> ir.Node | None:
    """Return the wall of a hole, under the name that it has in this solid.

    An image and a copy have a name of their own, as every shape in them.
    """
    match node:
        case ir.Mirror(child, plane):
            inner = _called(child, hole)
            return inner and ir.Mirror(inner, plane)
        case ir.Pattern(child, layout):
            inner = _called(child, hole)
            return inner and ir.Pattern(inner, layout)
        case ir.Cut(one, other) | ir.Join(one, other) | ir.Intersect(one, other):
            return _called(one, hole) or _called(other, hole)
    found = hole.find_in(node)
    if found is node:
        return ir.Bore(node)
    child = getattr(node, "child", None)
    return _called(child, hole) if child else None
