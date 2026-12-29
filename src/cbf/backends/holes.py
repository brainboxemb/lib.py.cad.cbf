"""Refuse a hole that does not start on the chosen face.

Both programs would drill it anyway when it hits material further on, but they measure
its depth from different places.

---
architecture: [ARCH-HOLE-01]
rules: [HOLE-04]
probes: [PROBE-HOLE-03, PROBE-HOLE-04]
"""

from cbf.backends.plan import Drilled
from cbf.errors import InvalidModelError

DRILL_POINT = 118.0
"""The angle of the point of a normal drill, in degrees."""


def refuse_beside(part: Drilled, is_on_face: list[bool]) -> None:
    """Refuse the first hole that is not on the face."""
    if all(is_on_face):
        return
    number, count = is_on_face.index(False) + 1, len(is_on_face)
    which = "The hole" if count == 1 else f"Hole {number} of {count}"
    raise InvalidModelError(
        f"{part.source}: {which} is not on the face that you chose. Its center must "
        "lie on what is left of that face."
    )
