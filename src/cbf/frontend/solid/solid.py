"""What every solid can do.

---
architecture: [ARCH-COPY-01, ARCH-OWN-01]
complexity: high
reason: Everything that an author can do with a solid is in one class.
"""

from collections.abc import Sequence
from copy import copy
from typing import TYPE_CHECKING, Any, ClassVar, Self

from cbf import ir
from cbf.errors import InvalidModelError
from cbf.frontend.geometry import Layout, Plane, places_of
from cbf.frontend.operands import refuse_itself, refuse_opening
from cbf.frontend.solid.holes import (
    Counterbore,
    Countersink,
    DrillPoint,
    Point,
    Thread,
    bottom_of,
    head_of,
    points_of,
    thread_of,
)
from cbf.frontend.solid.inside import inside_of, last_shell
from cbf.frontend.solid.own import check_sizes, take_faces
from cbf.frontend.solid.this import face_on
from cbf.frontend.source import model_line
from cbf.ir.values import Vector, vector

if TYPE_CHECKING:
    from cbf.frontend.solid.edges import Edges
    from cbf.frontend.solid.face import Face
    from cbf.frontend.solid.this import FaceOfThis

ORIGIN: Vector = (0.0, 0.0, 0.0)
_SIDES = (*ir.Box.sides, "face", "inside")


class Solid:
    """A 3D shape. Extend it to make a shape of your own, with sizes and build().

    at, move and rotate place the shape itself. Everything else returns another shape
    and leaves this one as it is.

    ---
    api: [API-SOLID]
    architecture: [ARCH-COPY-01, ARCH-OWN-01]
    """

    is_opening: ClassVar[bool] = False
    """Whether it goes through everything, so that it can only cut."""

    def __init__(self, **sizes: Any) -> None:
        """Make a shape of a class of the author.

        ---
        api: [API-SOLID]
        rules: [OWN-01, OWN-04]
        architecture: [ARCH-OWN-01]
        """
        kind = type(self)
        if not hasattr(kind, "build"):
            raise InvalidModelError(
                f"{kind.__name__} needs a method build() that returns a solid."
            )
        check_sizes(kind, Solid, sizes)
        vars(self).update(sizes)
        made = self.build()
        if not isinstance(made, Solid):
            raise InvalidModelError(
                f"build() of {kind.__name__} must return a solid, not "
                f"{type(made).__name__}."
            )
        refuse_opening(made)
        faces = take_faces(self)
        self._put(made.node)
        self._made = made.node
        self._faces = faces

    @classmethod
    def _of(cls, node: ir.Node, origin: Vector = ORIGIN) -> "Solid":
        """Return a combined solid."""
        solid = Solid.__new__(Solid)
        solid._put(node, origin)
        return solid

    def _put(self, node: ir.Node, origin: Vector = ORIGIN) -> None:
        self.node = node
        self.origin = origin

    def __setattr__(self, name: str, value: object) -> None:
        """Refuse another size after build(), because the shape would stay the same.

        ---
        rules: [OWN-01]
        """
        if "_faces" in vars(self) and name not in ("node", "origin"):
            kind = type(self).__name__
            raise InvalidModelError(
                f"You cannot change {name} of a {kind} that is already made. Give it "
                f"when you make one, as in {kind}({name}=...)."
            )
        super().__setattr__(name, value)

    def __getattr__(self, name: str) -> object:
        """Return a face that build() kept, or explain that there is no such face.

        ---
        rules: [OWN-02, OWN-05]
        """
        faces = vars(self).get("_faces", {})
        if name in faces:
            return faces[name].within(self._made, self.node)
        if name == "inside" and "_faces" in vars(self):
            return inside_of(self)
        if name not in _SIDES:
            raise AttributeError(f"{type(self).__name__} has no {name!r}.")
        if type(self) is Solid:
            raise InvalidModelError(
                f"A combined solid has no {name} of its own. Ask it of a shape in it, "
                f"as in plate.{name}."
            )
        raise InvalidModelError(f"A {type(self).__name__} has no {name}.")

    def copy(self) -> Self:
        """Return an equal solid at the same place.

        ---
        api: [API-COPY]
        architecture: [ARCH-COPY-01]
        """
        return copy(self)

    def __sub__(self, other: "Solid") -> "Solid":
        """Remove the material of other from this solid.

        ---
        api: [API-CUT]
        """
        if not isinstance(other, Solid):
            return NotImplemented
        refuse_itself(self, other)
        refuse_opening(self)
        return Solid._of(ir.Cut(self.node, other.node, model_line()), self.origin)

    def __add__(self, other: "Solid") -> "Solid":
        """Join this solid and other into one solid.

        ---
        api: [API-JOIN]
        """
        if not isinstance(other, Solid):
            return NotImplemented
        refuse_itself(self, other)
        refuse_opening(self, other)
        return Solid._of(ir.Join(self.node, other.node, model_line()), self.origin)

    def __and__(self, other: "Solid") -> "Solid":
        """Keep only the material that this solid and other share.

        ---
        api: [API-INTERSECT]
        """
        if not isinstance(other, Solid):
            return NotImplemented
        refuse_itself(self, other)
        refuse_opening(self, other)
        return Solid._of(ir.Intersect(self.node, other.node, model_line()), self.origin)

    def pattern(self, layout: Layout) -> Self:
        """Return this solid and its copies, together as one solid.

        ---
        api: [API-PATTERN]
        architecture: [ARCH-PATTERN-01]
        """
        node = ir.Pattern(self.node, places_of(layout), model_line())
        return self._placed(node, self.origin)

    def fillet(
        self, radius: float, *edges: "Edges", tangent_chain: bool = False
    ) -> Self:
        """Round the chosen edges.

        ---
        api: [API-FILLET]
        architecture: [ARCH-EDGE-01]
        """
        refuse_opening(self)
        choices = self._choices(edges)
        node = ir.Fillet(self.node, radius, choices, tangent_chain, model_line())
        return self._placed(node, self.origin)

    def chamfer(
        self, distance: float, *edges: "Edges", tangent_chain: bool = False
    ) -> Self:
        """Cut off the chosen edges, equally far on both faces.

        ---
        api: [API-CHAMFER]
        architecture: [ARCH-EDGE-01]
        """
        refuse_opening(self)
        choices = self._choices(edges)
        node = ir.Chamfer(self.node, distance, choices, tangent_chain, model_line())
        return self._placed(node, self.origin)

    def shell(
        self,
        thickness: float,
        *,
        open: "Face | FaceOfThis | Sequence[Face | FaceOfThis]" = (),  # noqa: A002
    ) -> Self:
        """Hollow this solid, and leave walls of one thickness.

        ---
        api: [API-SHELL]
        architecture: [ARCH-SHELL-01]
        """
        refuse_opening(self)
        if last_shell(self.node):
            raise InvalidModelError("This solid is hollow already.")
        given = open if isinstance(open, list | tuple) else [open]
        faces = [getattr(face_on(self, one), "node", None) for one in given]
        if not all(isinstance(face, ir.Face) for face in faces):
            raise InvalidModelError(
                "open needs a face, such as this.top, or a list of faces."
            )
        node = ir.Shell(self.node, thickness, tuple(faces), model_line())
        return self._placed(node, self.origin)

    def hole(
        self,
        face: "Face | FaceOfThis",
        thread: Thread | None = None,
        *,
        d: float | None = None,
        at: Point | Sequence[Point] = (0, 0),
        depth: float | None = None,
        head: Countersink | Counterbore | None = None,
        bottom: DrillPoint | None = None,
    ) -> Self:
        """Drill one or more equal holes, square to a flat face.

        ---
        api: [API-HOLE]
        architecture: [ARCH-HOLE-01]
        """
        refuse_opening(self)
        face = face_on(self, face)
        frame = getattr(face, "frame", None)
        if not isinstance(getattr(face, "node", None), ir.Face) or frame is None:
            raise InvalidModelError("hole needs one flat face, such as plate.top.")
        way = (points_of(at), d, depth, head_of(head), bottom_of(bottom))
        tapped = thread_of(thread, d)
        node = ir.Hole(self.node, face.node, frame, *way, tapped, model_line())
        return self._placed(node, self.origin)

    def move(self, x: float = 0, y: float = 0, z: float = 0) -> Self:
        """Move this solid by a distance, from where it is now.

        ---
        api: [API-MOVE]
        rules: [COPY-01]
        architecture: [ARCH-PLAN-01, ARCH-COPY-01]
        """
        node = ir.Move(self.node, (x, y, z))
        ox, oy, oz = self.origin
        dx, dy, dz = node.offset
        self.node = node
        self.origin = (ox + dx, oy + dy, oz + dz)
        return self

    def mirror(self, plane: "Plane | Face | FaceOfThis") -> Self:
        """Return the mirror image of this solid, as a second one.

        ---
        api: [API-MIRROR]
        rules: [MIRROR-01]
        architecture: [ARCH-MIRROR-01, ARCH-COPY-01]
        """
        frame = getattr(face_on(self, plane), "frame", None)
        if not isinstance(frame, ir.Frame):
            raise InvalidModelError(
                "mirror needs a plane, such as Plane.YZ, or one flat face, such as "
                "plate.left."
            )
        node = ir.Mirror(self.node, frame, model_line())
        return self._placed(node, ir.Frame().mirrored(frame).point(self.origin))

    def at(self, x: float = 0, y: float = 0, z: float = 0) -> Self:
        """Put this solid with its origin at a position, wherever it was.

        ---
        api: [API-AT]
        rules: [COPY-01]
        architecture: [ARCH-PLAN-01, ARCH-COPY-01]
        """
        target = vector((x, y, z), "position")
        tx, ty, tz = target
        ox, oy, oz = self.origin
        self.node = ir.Move(self.node, (tx - ox, ty - oy, tz - oz))
        self.origin = target
        return self

    def rotate(self, x: float = 0, y: float = 0, z: float = 0) -> Self:
        """Rotate this solid around its own origin.

        ---
        api: [API-ROTATE]
        rules: [COPY-01]
        architecture: [ARCH-PLAN-01, ARCH-COPY-01]
        """
        self.node = ir.Rotate(self.node, (x, y, z), self.origin)
        return self

    def _placed(self, node: ir.Node, origin: Vector) -> Self:
        """Return a copy with another node; a box stays a box, with its faces."""
        placed = copy(self)
        placed.node = node
        placed.origin = origin
        return placed

    def _choices(self, edges: tuple["Edges", ...]) -> tuple[ir.Edges, ...]:
        """Return the chosen edges, of this solid where no other shape is named."""
        choices = [getattr(item, "choice", None) for item in edges]
        if not choices or None in choices:
            raise InvalidModelError(
                "Choose the edges, as in fillet(1, Edges.around(plate.top))."
            )
        return tuple(item(self) if callable(item) else item for item in choices)
