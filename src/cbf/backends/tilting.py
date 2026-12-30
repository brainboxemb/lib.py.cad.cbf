"""Find what a draft tilts, and to which side of the fixed plane.

---
architecture: [ARCH-TAPER-01, ARCH-EDGE-01]
"""

from cbf.backends.edges import (
    Edge,
    Face,
    Side,
    names_of,
    nothing_left,
    rounds_between,
)
from cbf.backends.plan import Tilted
from cbf.errors import InvalidModelError
from cbf.ir.values import Vector

_MARGIN = 1e-4
"""In mm. Closer to the fixed plane than this counts as on it."""


def find_tilted(
    part: Tilted, faces: dict[str, Side], edges: list[Edge]
) -> tuple[list[str], Vector]:
    """Return the names of the faces to tilt, and the direction away from the plane.

    `faces` has every face of the solid, by the name that the program gives it.

    ---
    rules: [DRAFT-01, DRAFT-02]
    """
    chosen: set[Face] = set()
    for one in part.faces:
        names, options = names_of(one, faces)
        if not names:
            raise InvalidModelError(
                f"{part.source}: {nothing_left(one)}, so it cannot be tilted."
            )
        chosen |= options
    if any(one.with_rounds for one in part.faces):
        present = {face for side in faces.values() for face in side}
        chosen |= rounds_between(chosen, present)
    _refuse_smooth(part, chosen, edges)
    found = [name for name, side in faces.items() if side & chosen]
    return found, _away(part, chosen, edges)


def _refuse_smooth(part: Tilted, chosen: set[Face], edges: list[Edge]) -> None:
    """Refuse a face that runs on into one that stays, such as a round edge.

    MitCAD can leave out that round edge without an error, or refuse the draft.

    ---
    rules: [DRAFT-03]
    probes: [PROBE-DRAFT-01, PROBE-DRAFT-02]
    """
    for edge in edges:
        tilts = [bool(side & chosen) for side in edge.sides]
        if edge.is_smooth and any(tilts) and not all(tilts):
            raise InvalidModelError(
                f"{part.source}: A face of this draft runs on smoothly into a face "
                "that is not tilted, such as a round edge. Tilt both, or use draft "
                "before you round that edge."
            )


def _away(part: Tilted, chosen: set[Face], edges: list[Edge]) -> Vector:
    """Return the direction from the fixed plane to the faces.

    ---
    rules: [DRAFT-02]
    """
    normal = part.fixed.direction((0.0, 0.0, 1.0))
    heights = [
        sum(
            out * (value - start)
            for out, value, start in zip(normal, point, part.fixed.origin, strict=True)
        )
        for edge in edges
        if any(side & chosen for side in edge.sides)
        for point in edge.points
    ]
    is_above = max(heights, default=0.0) > _MARGIN
    is_below = min(heights, default=0.0) < -_MARGIN
    if is_above and is_below:
        raise InvalidModelError(
            f"{part.source}: The faces of this draft are on both sides of the fixed "
            "face. Choose a fixed face at one end of them."
        )
    return tuple(-value + 0.0 for value in normal) if is_below else normal
