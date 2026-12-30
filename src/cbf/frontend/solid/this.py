"""The faces of the shape that you work on, without its name.

---
architecture: [ARCH-EDGE-01]
"""

from collections.abc import Callable
from dataclasses import dataclass
from typing import TYPE_CHECKING

from cbf.errors import InvalidModelError
from cbf.ir import Frame

if TYPE_CHECKING:
    from cbf.frontend.solid.face import Face
    from cbf.frontend.solid.solid import Solid


@dataclass(frozen=True)
class FaceOfThis:
    """A face that is only known when a method of a shape uses it."""

    find: Callable[["Solid"], "Face"]
    text: str

    def __repr__(self) -> str:
        return self.text


def _face(side: str) -> property:
    """Make the property that names one face of the shape before the dot."""
    return property(
        lambda some: FaceOfThis(
            lambda solid: getattr(some._find(solid), side), f"{some}.{side}"
        ),
        doc=f"The {side} face.",
    )


class _Faces:
    """The names of the faces, outside or inside."""

    top = _face("top")
    bottom = _face("bottom")
    left = _face("left")
    right = _face("right")
    front = _face("front")
    back = _face("back")
    side = _face("side")

    def face(self, name: str) -> FaceOfThis:
        """Return the face that a named segment of an outline made."""
        return FaceOfThis(
            lambda solid: self._find(solid).face(name), f"{self}.face({name!r})"
        )

    def __getattr__(self, name: str) -> FaceOfThis:
        """Return a face that build() of an own shape kept.

        ---
        rules: [OWN-02, OWN-05]
        architecture: [ARCH-OWN-01]
        """
        if name.startswith("_"):
            raise AttributeError(name)
        return FaceOfThis(lambda solid: self._own_face(solid, name), f"{self}.{name}")

    def _own_face(self, solid: "Solid", name: str) -> "Face":
        """Return a face by the name that build() gave it."""
        face = getattr(self._find(solid), name, None)
        if not hasattr(face, "frame"):
            raise InvalidModelError(f"A {type(solid).__name__} has no face {name!r}.")
        return face


class _InsideOfThis(_Faces):
    """The faces inside the shape before the dot, when that is hollow."""

    def _find(self, solid: "Solid") -> object:
        return solid.inside

    def __repr__(self) -> str:
        return "this.inside"


class This(_Faces):
    """The shape that you work on: the one before the dot.

    ---
    api: [API-THIS]
    rules: [THIS-01]
    architecture: [ARCH-EDGE-01]
    """

    inside = _InsideOfThis()

    def _find(self, solid: "Solid") -> object:
        return solid

    def __repr__(self) -> str:
        return "this"


this = This()


def face_on(solid: "Solid", face: object) -> object:
    """Return the face that is meant when a method of this solid gets it."""
    return face.find(solid) if isinstance(face, FaceOfThis) else face


def frame_of(solid: "Solid", plane: object, method: str) -> Frame:
    """Return where a plane or a flat face lies that a method of this solid gets."""
    frame = getattr(face_on(solid, plane), "frame", None)
    if not isinstance(frame, Frame):
        raise InvalidModelError(
            f"{method} needs a plane, such as Plane.YZ, or one flat face, such as "
            "plate.left."
        )
    return frame
