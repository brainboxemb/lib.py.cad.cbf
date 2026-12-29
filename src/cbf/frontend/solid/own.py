"""What a class of the author has: its sizes, and the faces that build() kept.

---
architecture: [ARCH-OWN-01]
"""

import inspect
from typing import Any

from cbf.errors import InvalidModelError
from cbf.frontend.solid.face import Face
from cbf.frontend.solid.this import FaceOfThis

_IN_USE = ("face", "inside")
"""What this has already, besides the faces."""


def sizes_of(kind: type, base: type) -> dict[str, Any]:
    """Return the sizes at the top of a class, also those of a class that it extends.

    ---
    rules: [OWN-01]
    """
    above = kind.__mro__[: kind.__mro__.index(base)]
    return {
        name: value
        for one in reversed(above)
        for name, value in vars(one).items()
        if not name.startswith("_") and not _is_code(value)
    }


def check_sizes(kind: type, base: type, given: dict[str, Any]) -> None:
    """Refuse a size that the class does not have.

    ---
    rules: [OWN-01]
    """
    known = sizes_of(kind, base)
    for name in given:
        if name not in known:
            names = ", ".join(known) or "none"
            raise InvalidModelError(
                f"A {kind.__name__} has no size {name!r}. Sizes: {names}."
            )


def take_faces(solid: object) -> dict[str, Face]:
    """Take the faces that build() kept, because they have to follow the solid.

    ---
    rules: [OWN-02, OWN-03]
    """
    kind = type(solid)
    faces = {}
    for name, value in list(vars(solid).items()):
        if name.startswith("_"):
            continue
        if isinstance(value, FaceOfThis) or hasattr(value, "node"):
            if not isinstance(value, Face):
                raise InvalidModelError(
                    f"self.{name} is not a face of a shape. Keep a face, as in "
                    f"self.{name} = plate.top. For use in build() only, call it "
                    f"self._{name}."
                )
            if hasattr(kind, name) or name in _IN_USE:
                raise InvalidModelError(
                    f"A {kind.__name__} already has something else with the name "
                    f"{name!r}. Give the face another name."
                )
            faces[name] = vars(solid).pop(name)
    return faces


def _is_code(value: object) -> bool:
    """Tell whether something in a class is a method or a class, and not a size."""
    code = property | staticmethod | classmethod
    return isinstance(value, code) or inspect.isroutine(value) or inspect.isclass(value)
