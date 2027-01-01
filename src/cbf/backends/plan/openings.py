"""Find where a drawing is cut through everything.

---
architecture: [ARCH-THROUGH-01]
complexity: medium
reason: One function looks at every kind of part that can hold an opening.
"""

from cbf import ir
from cbf.backends.plan.layouts import refuse_growing
from cbf.backends.plan.parts import (
    Combined,
    Drawing,
    Mirrored,
    Opened,
    Opening,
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
    if isinstance(base, Opened) and (both := _with_image(base, tool)):
        return Opened(base.base, both, source)
    if isinstance(base, Opened):
        return Opened(base.base, base.openings + openings, source)
    return Opened(base, openings, source)


def _with_image(base: Opened, tool: Part) -> tuple[Opening, ...] | None:
    """Return the openings of a base, one of them together with its image.

    Then the program mirrors that cut. It can do so while the image stays on the plane
    of the drawing.

    ---
    architecture: [ARCH-MIRROR-01]
    """
    if not isinstance(tool, Mirrored) or len(found := _openings(tool.base)) != 1:
        return None
    (one,), layout = found, tool.layout
    first = one.base if isinstance(one, Patterned) else one
    if one not in base.openings or not isinstance(first, Placed):
        return None
    if not layout.stays_on(first.frame) or getattr(one, "layout", layout).skip:
        return None
    both = Patterned(one, layout, tool.source)
    return tuple(both if opening == one else opening for opening in base.openings)


def open_apart(base: Part, tool: Part, source: Source) -> Opened | None:
    """Do the same, but keep it apart from the openings before it."""
    openings = _openings(tool)
    return Opened(base, openings, source) if openings else None


def refuse_alone(part: Part) -> Part:
    """Refuse a model that is only an opening, because that has no size.

    ---
    rules: [THROUGH-03]
    """
    if openings := _openings(part):
        line = _written_out(openings[0])[0].named.solid.source
        raise InvalidModelError(
            f"{line}: This model is only an extrude with "
            "through_all=True. Cut it from a solid."
        )
    return part


def goes_up(frame: Frame) -> bool:
    """Tell whether an opening goes to the side that its sketch faces in the program.

    It goes down from the face. In a mirror image, x and y of the sketch make a plane
    that faces the other way.
    """
    return frame.is_mirrored


def _openings(part: Part) -> tuple[Opening, ...]:
    """Return the cuts that a pattern or a mirror makes of an opening.

    A program repeats one cut itself while the copies stay on the plane of the drawing.
    Elsewhere SolidCraft keeps the length that the first cut had, and in a pattern of a
    pattern it leaves out a place. Then every place gets a cut of its own.

    ---
    probes: [PROBE-PATTERN-05, PROBE-PATTERN-06]
    """
    match part:
        case Placed(Drawing(swept=ir.Through())):
            return (part,)
        case Patterned(Placed(Drawing(swept=ir.Through()), frame), layout) if (
            layout.stays_on(frame)
        ):
            return (part,)
        case Patterned(base, layout):
            places = layout.places
        case Mirrored(base, layout):
            places = layout.places[1:]
        case Combined("join", base, tools):  # A grid that was split in rows.
            return tuple(one for row in (base, *tools) for one in _openings(row))
        case _:
            return ()
    found = _openings(base)
    if found:
        refuse_growing(layout, "a cut that the program cannot repeat", part.source)
    return tuple(
        Placed(one.solid, layout.put(one.frame, place))
        for place in places
        for opening in found
        for one in _written_out(opening)
    )


def _written_out(opening: Opening) -> list[Placed]:
    """Return a cut for every place of a pattern."""
    if isinstance(opening, Placed):
        return [opening]
    layout = opening.layout
    refuse_growing(layout, "a cut that the program cannot repeat", opening.source)
    return [
        Placed(first.solid, layout.put(first.frame, place))
        for place in layout.places
        for first in _written_out(opening.base)
    ]
