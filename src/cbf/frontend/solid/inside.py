"""The faces inside a hollow shape.

---
architecture: [ARCH-SHELL-01, ARCH-EDGE-01]
"""

from collections.abc import Callable
from dataclasses import replace
from typing import TYPE_CHECKING

from cbf import ir
from cbf.errors import InvalidModelError
from cbf.ir import Frame
from cbf.ir.frame import rotation_matrix

if TYPE_CHECKING:
    from cbf.frontend.solid.shape import Face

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

    def __init__(self, name: str, shell: ir.Shell, face: Callable[..., "Face"]) -> None:
        self._name = name
        self._shell = shell
        self._outside = face
        """Give the face of the shape itself, by its side or by a name."""

    def face(self, name: str) -> "Face":
        """Return the inside of the face that a named segment of an outline made."""
        return self._inside(self._outside("face", name), name)

    def _of(self, side: str) -> "Face":
        return self._inside(self._outside(side), side)

    def _inside(self, face: "Face", text: str) -> "Face":
        """Return the face behind a wall; behind an open side there is none."""
        side = face.node.side
        is_open = {one.side for one in self._shell.open}
        if side in is_open or ("side" in is_open and side not in _ENDS):
            raise InvalidModelError(
                f"The {text} of this {self._name} is open, so it has no inside."
            )
        frame = face.frame and _behind(face.frame, self._shell.thickness)
        return replace(face, node=replace(face.node, is_inside=True), frame=frame)


def last_shell(node: ir.Node) -> ir.Shell | None:
    """Return how a shape was made hollow, also when it was changed or moved later."""
    while not isinstance(node, ir.Basic):
        if isinstance(node, ir.Shell):
            return node
        if not hasattr(node, "child"):
            return None
        node = node.child
    return None


def _behind(outside: Frame, thickness: float) -> Frame:
    """Lay a sketch on the inside of a wall, as you see it from inside.

    It is turned over about its x or its y, the one that leaves y going up, or else x
    going to the right.
    """
    back = outside.moved((0.0, 0.0, -thickness))

    def upright(frame: Frame) -> tuple[float, float]:
        return frame.direction((0, 1, 0))[2], frame.direction((1, 0, 0))[0]

    return max((back.inside(turn) for turn in _TURNS), key=upright)
