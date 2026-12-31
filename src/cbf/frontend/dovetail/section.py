"""The outline of a dovetail, square to the way it slides.

An outline is calculated for its right half, from the foot to the wide side. Heights
are above the face that the rail stands on.

---
architecture: [ARCH-DOVETAIL-01]
complexity: medium
reason: The corners of the outline, and whether they fit, are one calculation.
"""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from cbf.errors import InvalidModelError
from cbf.frontend.parameters.cadmath import cos, sin, tan
from cbf.frontend.sketch import Outline
from cbf.ir import Point
from cbf.ir.linked import value_of

if TYPE_CHECKING:
    from cbf.frontend.dovetail.dovetail import Dovetail

_LEAST = 1e-6
"""In mm. A straight part that is shorter than this is no line."""


@dataclass(frozen=True)
class Sizes:
    """Which outline of a slide it is."""

    is_groove: bool = False
    lead: float = 0
    """How far every wall is moved outwards, at the end where the rail comes in."""
    printer: float = 0
    """The same over the whole length, for what the printer does."""


@dataclass(frozen=True)
class _Corner:
    """A corner between two straight parts, before it becomes round."""

    x: float
    z: float
    before: Point
    """The direction in which the outline comes here."""
    after: Point
    half: float
    """Half of the angle that the outline turns."""
    grow: float
    """How much larger the radius is than what the author gave."""
    part: str
    """The straight part that ends here."""

    def on(self, way: Point, distance: float) -> Point:
        return self.x + distance * way[0], self.z + distance * way[1]


def draw(slide: "Dovetail", sizes: Sizes, shift: float) -> None:
    """Draw the outline on the open sketch. Shift makes each side that much wider.

    ---
    rules: [DOVETAIL-01, DOVETAIL-02, DOVETAIL-03]
    """
    corners = _corners(slide, sizes, shift)
    _check(slide, sizes, corners)
    if slide.radius:
        right, middle = _start_round(slide, corners[0])
        radii = [None, None] + [slide.radius + one.grow for one in corners[1:]]
        right += [(one.x, one.z) for one in corners[1:]]
    else:
        middle = None
        right = [point for one in corners for point in _cut_off(slide, one)]
        radii = [None] * len(right)
    _draw_both_halves(right, radii, middle, -1 if sizes.is_groove else 1)


def _corners(slide: "Dovetail", sizes: Sizes, shift: float) -> list[_Corner]:
    """Return the corners of the right half, from the foot up."""
    clearance = slide.clearance if sizes.is_groove else 0
    # Every wall moves by the same distance, measured square to it.
    out = clearance + sizes.lead + sizes.printer
    slope = slide.angle
    up, along, flank = (0, 1), (-1, 0), (cos(slope), sin(slope))
    wide, top = slide.width / 2 + shift, slide.height
    foot = wide - (top - slide.lip - slide.neck) / tan(slope)
    # A corner between an upright wall and the flank also moves down by this.
    bend = 45 - slope / 2
    down = out * tan(bend)
    # Around a round corner of the rail the groove has a larger radius, and the other
    # way round. At the foot the two faces touch, so there both have the same one.
    inner = slide.clearance - clearance
    if slide.neck:
        corners = [
            _Corner(foot + out, 0, along, up, 45, 0, "foot"),
            _Corner(foot + out, slide.neck - down, up, flank, bend, inner, "neck"),
        ]
    else:
        x = foot + out / sin(slope)
        corners = [_Corner(x, 0, along, flank, 90 - slope / 2, 0, "foot")]
    if slide.lip:
        z = top - slide.lip - down
        return corners + [
            _Corner(wide + out, z, flank, up, bend, clearance, "sloping side"),
            _Corner(wide + out, top + out, up, along, 45, clearance, "lip"),
        ]
    x = wide + out / tan(slope) + out / sin(slope)
    edge = (flank, along, 90 - slope / 2, clearance, "sloping side")
    return [*corners, _Corner(x, top + out, *edge)]


def _start_round(slide: "Dovetail", foot: _Corner) -> tuple[list[Point], Point]:
    """Return both ends of the arc at the foot, and a point on it.

    It has no line before it: the arc begins on the face that the rail stands on.
    """
    reach = slide.radius * tan(foot.half)
    to_arc = slide.radius / cos(foot.half) - slide.radius
    ways = zip(foot.before, foot.after, strict=True)
    x, z = ((after - before) / (2 * sin(foot.half)) for before, after in ways)
    ends = [foot.on(foot.before, -reach), foot.on(foot.after, reach)]
    return ends, foot.on((x, z), to_arc)


def _cut_off(slide: "Dovetail", corner: _Corner) -> list[Point]:
    """Return the corner, or the two points that a chamfer makes of it."""
    if not slide.chamfer:
        return [(corner.x, corner.z)]
    reach = _reach(slide, corner)
    return [corner.on(corner.before, -reach), corner.on(corner.after, reach)]


def _reach(slide: "Dovetail", corner: _Corner) -> float:
    """Return how much a round or cut corner takes of the straight parts beside it."""
    if slide.radius:
        return (slide.radius + corner.grow) * tan(corner.half)
    if slide.chamfer:
        return slide.chamfer + corner.grow * tan(corner.half / 2) / cos(corner.half)
    return 0


def _draw_both_halves(
    right: list[Point], radii: list[float | None], middle: Point | None, up: int
) -> None:
    """Draw the right half and its mirror image, from the right foot around."""
    (x, z), *rest = right
    outline = Outline(x, up * z)
    for index, ((x, z), radius) in enumerate(zip(rest, radii[1:], strict=True)):
        if middle and index == 0:
            outline.arc_to(x, up * z, through=(middle[0], up * middle[1]))
        else:
            outline.line_to(x, up * z, radius=radius)
    back = list(zip(reversed(right), reversed(radii), strict=True))
    for index, ((x, z), radius) in enumerate(back):
        if middle and index == len(back) - 1:
            outline.arc_to(-x, up * z, through=(-middle[0], up * middle[1]))
        else:
            name = "flat" if index == 0 else None
            outline.line_to(-x, up * z, radius=radius, name=name)
    outline.close()


def _check(slide: "Dovetail", sizes: Sizes, corners: list[_Corner]) -> None:
    """Refuse sizes for which a part of the outline is not there.

    ---
    rules: [DOVETAIL-06]
    """
    if slide.lip + slide.neck >= slide.height:
        raise InvalidModelError(
            "The lip and the neck of a dovetail must together be less than its height, "
            f"got {slide.lip:g} and {slide.neck:g} for a height of {slide.height:g}."
        )
    if min(one.x for one in corners) < _LEAST:
        raise InvalidModelError(
            "This dovetail has nothing left at its foot. Make the width larger, or the "
            "height smaller, or the angle larger"
            f"{', or the taper smaller' if slide.taper else ''}."
        )
    for one, other in zip(corners, corners[1:], strict=False):
        rise = value_of(other.z) - value_of(one.z)
        length = rise / value_of(other.before[1])
        _check_part(slide, sizes, other.part, length, [one, other])
    _check_part(slide, sizes, "wide side", value_of(corners[-1].x), corners[-1:])


def _check_part(
    slide: "Dovetail", sizes: Sizes, part: str, length: float, ends: list[_Corner]
) -> None:
    """Refuse a straight part that is too short for the corners at its ends."""
    place = f"The {part} of the {'groove' if sizes.is_groove else 'rail'}"
    if length < _LEAST:
        cause = f"clearance of {slide.clearance:g}"
        if sizes.lead:
            cause = f"lead of {abs(sizes.lead):g}"
        if sizes.printer:
            more = f"compensation of {abs(sizes.printer):g}"
            only = not sizes.lead and not sizes.is_groove
            cause = more if only else f"{cause} and a {more}"
        raise InvalidModelError(f"{place} is too short for a {cause}.")
    used = sum(value_of(_reach(slide, one)) for one in ends)
    if not used or length - used >= _LEAST:
        return
    # The clearance takes a part too, so what each mm more takes says what fits.
    name, each = "chamfer", len(ends)
    if slide.radius:
        name, each = "radius", sum(value_of(tan(one.half)) for one in ends)
    now = value_of(getattr(slide, name))
    most = now - (used - length) / each
    fits = f"It must be less than {most:.3g}." if most > 0 else "None fits."
    where = " at its lead" if sizes.lead else ""
    raise InvalidModelError(
        f"{place} is too short{where} for a {name} of {now:g}. {fits}"
    )
