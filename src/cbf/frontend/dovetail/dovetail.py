"""The slide that a rail and a groove share.

---
architecture: [ARCH-DOVETAIL-01]
complexity: medium
reason: The sizes, and the two solids that are made of them, belong together.
"""

from dataclasses import dataclass, field

from cbf.errors import InvalidModelError
from cbf.frontend.compensation import Compensation, side_of
from cbf.frontend.dovetail.section import Sizes, draw
from cbf.frontend.geometry import FACING, Anchor, Plane
from cbf.frontend.parameters import cadmath
from cbf.frontend.sketch import Sketch, Swept
from cbf.frontend.solid import Box, Solid
from cbf.frontend.solid.face import Face
from cbf.ir import Frame
from cbf.ir.linked import Calculation
from cbf.ir.values import angle, number, size

_OPTIONAL = ("lip", "neck", "radius", "chamfer")


@dataclass(frozen=True)
class Dovetail:
    """A slide that holds: a rail that is wider at its top, and a groove around it.

    ---
    api: [API-DOVETAIL]
    rules: [DOVETAIL-01, DOVETAIL-02, DOVETAIL-04, DOVETAIL-06]
    architecture: [ARCH-DOVETAIL-01]
    """

    width: float
    height: float
    clearance: float = field(kw_only=True)
    angle: float = field(kw_only=True, default=45)
    lip: float = field(kw_only=True, default=0)
    neck: float = field(kw_only=True, default=0)
    radius: float = field(kw_only=True, default=0)
    chamfer: float = field(kw_only=True, default=0)
    taper: float = field(kw_only=True, default=0)

    def __post_init__(self) -> None:
        checked = {
            name: size(getattr(self, name), name) for name in ("width", "height")
        }
        checked["clearance"] = _zero_or_more(
            number(self.clearance, "clearance"), "clearance"
        )
        checked |= {name: _optional(getattr(self, name), name) for name in _OPTIONAL}
        checked["angle"] = angle(self.angle, "angle")
        checked["taper"] = _chosen(angle(self.taper, "taper"), "taper")
        for name, value in checked.items():
            object.__setattr__(self, name, value)
        if not 0 < self.angle < 90:
            raise InvalidModelError(
                f"angle must be between 0 and 90 degrees, got {self.angle:g}. At 90 "
                "the sides are upright, and hold nothing."
            )
        if self.taper >= 45:
            raise InvalidModelError(
                f"taper must be less than 45 degrees, got {self.taper:g}."
            )
        if self.radius and self.chamfer:
            raise InvalidModelError("Give a dovetail either a radius or a chamfer.")

    def rail(
        self,
        length: float,
        *,
        lead: float = 0,
        compensation: Compensation | None = None,
    ) -> Solid:
        """Make the rail, which stands on the XY plane and runs along X.

        ---
        api: [API-DOVETAIL-RAIL]
        rules: [DOVETAIL-01, DOVETAIL-03, DOVETAIL-05, DOVETAIL-07]
        """
        return Rail(
            slide=self,
            length=size(length, "length"),
            lead=_lead(lead, length),
            printer=-side_of(compensation, self.width),
        )

    def groove(
        self,
        length: float,
        *,
        lead: float = 0,
        entry: float = 0,
        compensation: Compensation | None = None,
    ) -> Solid:
        """Make the groove to cut away, which goes down from the XY plane along X.

        ---
        api: [API-DOVETAIL-GROOVE]
        rules: [DOVETAIL-02, DOVETAIL-03, DOVETAIL-05, DOVETAIL-07]
        """
        return Groove(
            slide=self,
            length=size(length, "length"),
            lead=_lead(lead, length),
            entry=_optional(entry, "entry"),
            printer=side_of(compensation, self.width),
        )

    def _section(self, x: float, sizes: Sizes) -> Sketch:
        """Draw the outline at a place along the slide. The right is narrower."""
        with Sketch(Plane.YZ.offset(x)) as section:
            draw(self, sizes, shift=-x * cadmath.tan(self.taper) if self.taper else 0)
        return section

    def _part(self, start: float, end: float, first: Sizes, last: Sizes) -> Swept:
        """Go from one section to the next one."""
        if first == last and not self.taper:
            return self._section(start, first).extrude(end - start)
        return self._section(start, first).loft(self._section(end, last))


class Rail(Solid):
    """The part that stands out, with the sizes that the author gave.

    ---
    rules: [DOVETAIL-01, DOVETAIL-05, DOVETAIL-07]
    architecture: [ARCH-DOVETAIL-01]
    """

    slide = None
    length = 0
    lead = 0
    printer = 0

    def build(self) -> Solid:
        slide, start, end = self.slide, -self.length / 2, self.length / 2
        full = Sizes(printer=self.printer)
        body = slide._part(start, end - self.lead, full, full)
        self.top = _flat_face(body, Plane.XY.offset(slide.height + self.printer).frame)
        self.left, self.right = body.bottom, body.top
        self.side = body.side
        if not self.lead:
            return body
        small = Sizes(lead=-self.lead, printer=self.printer)
        tip = slide._part(end - self.lead, end, full, small)
        self.right = tip.top
        return body + tip


class Groove(Solid):
    """What is cut away for the rail: the same outline, larger by the clearance.

    ---
    rules: [DOVETAIL-02, DOVETAIL-05, DOVETAIL-07]
    architecture: [ARCH-DOVETAIL-01]
    """

    slide = None
    length = 0
    lead = 0
    entry = 0
    printer = 0

    def build(self) -> Solid:
        slide, start, end = self.slide, -self.length / 2, self.length / 2
        full = Sizes(is_groove=True, printer=self.printer)
        body = slide._part(start + self.lead, end, full, full)
        room = slide.clearance + self.printer
        depth = slide.height + room
        flat = Plane.XY.offset(-depth).frame.inside(FACING["bottom"])
        self.bottom = _flat_face(body, flat)
        self.left, self.right = body.bottom, body.top
        self.side = body.side
        made: Solid = body
        if self.lead:
            wide = Sizes(is_groove=True, lead=self.lead, printer=self.printer)
            mouth = slide._part(start, start + self.lead, wide, full)
            self.left = mouth.bottom
            made = made + mouth
        if self.entry:
            grown = room + self.lead
            width = slide.width + 2 * grown
            if slide.taper:
                width = width + self.length * cadmath.tan(slide.taper)
            pocket = Box(self.entry, width, slide.height + grown, anchor=Anchor.TOP)
            self.left = pocket.left
            made = made + pocket.at(x=start - self.entry / 2)
        return made


def _flat_face(body: Swept, lies: Frame) -> Face:
    """Return the wide side, and remember where it is, so that you can draw on it."""
    side = body.face("flat").node.side
    body._flat[side] = lies
    return body._face(side)


def _optional(value: float, name: str) -> float:
    return _chosen(number(value, name), name)


def _zero_or_more(value: float, name: str) -> float:
    if value < 0:
        raise InvalidModelError(f"{name} must be 0 or more, got {value:g}.")
    return value


def _chosen(value: float, name: str) -> float:
    """Return a size that may be left out.

    Without it the drawing has fewer lines, and a parameter cannot add them later.

    ---
    rules: [DOVETAIL-04]
    """
    if not _zero_or_more(value, name) and isinstance(value, Calculation):
        raise InvalidModelError(
            f"{name} follows a parameter that is 0 now, and then it is left out. Give "
            f"the parameter another value, or leave {name} out."
        )
    return value


def _lead(value: float, length: float) -> float:
    lead = _optional(value, "lead")
    if lead >= number(length, "length"):
        raise InvalidModelError(
            f"lead must be less than the length, got {lead:g} for a length of "
            f"{number(length, 'length'):g}."
        )
    return lead
