"""The faces inside a hollow shape.

---
architecture: [ARCH-SHELL-01, ARCH-EDGE-01, ARCH-OWN-01]
complexity: medium
reason: What an author can ask stands beside where that face lies.
"""

import math
from collections.abc import Callable
from dataclasses import replace
from typing import TYPE_CHECKING

from cbf import ir
from cbf.errors import InvalidModelError
from cbf.ir import Frame
from cbf.ir.frame import rotation_matrix

if TYPE_CHECKING:
    from cbf.frontend.solid.face import Face
    from cbf.frontend.solid.solid import Solid

_ENDS = ("top", "bottom")
_TURNS = [Frame(rotation_matrix(angles)) for angles in ((180, 0, 0), (0, 180, 0))]
"""The two ways to look at a plane from its other side, with straight axes."""


def _face(side: str) -> property:
    """Make the property that names the inside of one face."""
    return property(
        lambda inside: inside._of(side), doc=f"The inside of the {side} face."
    )


class Inside:
    """The inside of a hollow shape, with a face behind every wall.

    ---
    rules: [SHELL-03]
    architecture: [ARCH-SHELL-01]
    """

    top = _face("top")
    bottom = _face("bottom")
    left = _face("left")
    right = _face("right")
    front = _face("front")
    back = _face("back")
    side = _face("side")

    def __init__(self, name: str, node: ir.Node, face: Callable[..., "Face"]) -> None:
        self._name = name
        self._node = node
        self._shell = last_shell(node)
        self._outside = face
        """Give the face of the shape itself, by its side or by a name."""

    def face(self, name: str) -> "Face":
        """Return the inside of the face that a named segment of an outline made."""
        return self._inside(self._outside("face", name), name)

    def __getattr__(self, name: str) -> "Face":
        """Return the inside of a face that build() of an own shape kept.

        ---
        rules: [OWN-05]
        """
        if name.startswith("_"):
            raise AttributeError(name)
        return self._of(name)

    def _of(self, side: str) -> "Face":
        return self._inside(self._outside(side), side)

    def _inside(self, face: "Face", text: str) -> "Face":
        """Return the face behind a wall; behind an open side there is none."""
        side = face.node.side
        if face.node.is_inside:
            raise InvalidModelError(
                f"The {text} of this {self._name} is a face inside already."
            )
        shape = _named(face.node)
        is_open = {one.side for one in self._shell.open if _named(one) == shape}
        if side in is_open or ("side" in is_open and side not in _ENDS):
            raise InvalidModelError(
                f"The {text} of this {self._name} is open, so it has no inside."
            )
        frame = face.frame and _behind(
            face.frame, _thickness_at(face.frame, self._node)
        )
        return replace(face, node=replace(face.node, is_inside=True), frame=frame)


def inside_of(solid: "Solid") -> Inside:
    """Return the faces inside a shape, after shell."""
    name = type(solid).__name__
    if last_shell(solid.node) is None:
        raise InvalidModelError(
            f"This {name} has no inside, because it is not hollow. Use shell first."
        )

    def outside(side: str, *names: str) -> "Face":
        face = getattr(solid, side)
        return face(*names) if names else face

    return Inside(name, solid.node, outside)


def _named(face: ir.Face) -> ir.Node | None:
    """Return which shape in an own shape has this face; any other shape is just one."""
    return face.shape.child if isinstance(face.shape, ir.Within) else None


def last_shell(node: ir.Node) -> ir.Shell | None:
    """Return how a shape was made hollow, also when it was changed or moved later."""
    while not isinstance(node, ir.Basic):
        if isinstance(node, ir.Shell):
            return node
        if not hasattr(node, "child"):
            return None
        node = node.child
    return None


def _thickness_at(outside: Frame, node: ir.Node) -> float:
    """Return how thick the wall behind a face is, also when it was scaled later.

    We go back to the moment of the shell, and remember where the face looked then.

    ---
    rules: [SCALE-02]
    """
    normal, larger = outside.direction((0.0, 0.0, 1.0)), 1.0
    while not isinstance(node, ir.Shell):
        match node:
            case ir.Rotate():
                turn = Frame(rotation_matrix(node.angles))
                normal = Frame().seen_from(turn).direction(normal)
            case ir.Mirror():
                normal = Frame().mirrored(node.plane).direction(normal)
            case ir.Scale():
                there = [a * b for a, b in zip(normal, node.factors, strict=True)]
                length = math.hypot(*there)
                larger *= length
                normal = tuple(number / length for number in there)
        node = node.child
    return node.thickness * larger


def _behind(outside: Frame, thickness: float) -> Frame:
    """Lay a sketch on the inside of a wall, as you see it from inside.

    It is turned over about its x or its y, the one that leaves y going up, or else x
    going to the right.
    """
    back = outside.moved((0.0, 0.0, -thickness))

    def upright(frame: Frame) -> tuple[float, float]:
        return frame.direction((0, 1, 0))[2], frame.direction((1, 0, 0))[0]

    return max((back.inside(turn) for turn in _TURNS), key=upright)
