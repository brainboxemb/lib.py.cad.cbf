"""Find where a drawing is cut through everything.

---
architecture: [ARCH-THROUGH-01]
"""

from cbf import ir
from cbf.backends.plan.parts import (
    Combined,
    Drawing,
    Mirrored,
    Opened,
    Part,
    Patterned,
    Placed,
)
from cbf.errors import InvalidModelError
from cbf.ir import Frame, Source


def open_up(base: Part, tool: Part, source: Source) -> Opened | None:
    """Cut with a tool that goes through everything; None when it is another tool."""
    openings = _openings(tool)
    if not openings:
        return None
    if isinstance(base, Opened):
        return Opened(base.base, base.openings + openings, source)
    return Opened(base, openings, source)


def refuse_alone(part: Part) -> Part:
    """Refuse a model that is only an opening, because that has no size.

    ---
    rules: [THROUGH-03]
    """
    if openings := _openings(part):
        raise InvalidModelError(
            f"{openings[0].named.solid.source}: This model is only an extrude with "
            "through_all=True. Cut it from a solid."
        )
    return part


def goes_up(frame: Frame) -> bool:
    """Tell whether an opening goes to the side that its sketch faces in the program.

    It goes down from the face. In a mirror image, x and y of the sketch make a plane
    that faces the other way.
    """
    return frame.is_mirrored


def _openings(part: Part) -> tuple[Placed, ...]:
    """Return an opening at every place where a pattern or a mirror puts it.

    A program can only cut with it, and not make a body of it to copy.
    """
    match part:
        case Placed(Drawing(swept=ir.Through())):
            return (part,)
        case Patterned(base, layout):
            places = layout.places
        case Mirrored(base, layout):
            places = layout.places[1:]
        case Combined("join", base, tools):  # A grid that was split in rows.
            return tuple(one for row in (base, *tools) for one in _openings(row))
        case _:
            return ()
    return tuple(
        Placed(one.solid, layout.put(one.frame, place))
        for place in places
        for one in _openings(base)
    )
