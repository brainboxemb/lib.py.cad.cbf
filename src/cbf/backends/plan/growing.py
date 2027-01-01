"""Find the shapes of which a parameter decides how many there are.

A fillet or a chamfer has a list of edges in the CAD program. That list does not grow
when there are more copies, so the new ones would stay as they are without a message.

---
architecture: [ARCH-PARAMETER-01, ARCH-PATTERN-01]
complexity: medium
reason: One function has a case for every part that repeats something.
"""

from collections.abc import Iterable, Iterator

from cbf import ir
from cbf.backends.plan.layouts import Layout, grows
from cbf.backends.plan.parts import (
    Again,
    Combined,
    Drawing,
    Drilled,
    Mirrored,
    Opened,
    Part,
    Patterned,
    Placed,
    Repeated,
    Step,
)


def growing(part: Part) -> set[Placed]:
    """Return every shape in a part of which there can be more or fewer later."""
    match part:
        case Placed(solid):
            is_growing = isinstance(solid, Drawing) and any(
                isinstance(one, Repeated) and grows(one.layout) for one in solid.shapes
            )
            return {part.named} if is_growing else set()
        case Patterned(base, layout) | Mirrored(base, layout):
            found = set(_shapes(base)) if grows(layout) else growing(base)
            return _everywhere(found, layout)
        case Combined(_, base, others) | Opened(base, others):
            return growing(base).union(*map(growing, others))
        case Step(inner):
            return growing(inner)
        case Again(base, steps, _, layout):
            found = growing(base)
            repeated = set(_made_by(steps, base))
            moving = repeated if grows(layout) else repeated & found
            return found | _everywhere(moving, layout)
    return growing(part.base)


def _everywhere(shapes: set[Placed], layout: Layout) -> set[Placed]:
    """Return shapes together with their copies."""
    return {
        Placed(one.solid, layout.put(one.frame, place), one.later)
        for one in shapes
        for place in layout.places
    }


def _shapes(part: Part) -> Iterator[Placed]:
    """Give every basic shape in a part, in all its places."""
    match part:
        case Placed():
            yield part.named
        case Patterned(base, layout) | Mirrored(base, layout):
            yield from _everywhere(set(_shapes(base)), layout)
        case Combined(_, base, others) | Opened(base, others):
            for one in (base, *others):
                yield from _shapes(one)
        case Step(inner):
            yield from _shapes(inner)
        case Drilled(base):
            yield from _shapes(base)
            yield from part.bores
        case _:
            yield from _shapes(part.base)


def _made_by(steps: Iterable[ir.Node], part: Part) -> Iterator[Placed]:
    """Give the shapes that some steps in a part cut away or join, with their copies."""
    match part:
        case Step(Combined(_, base, others) | Opened(base, others), node):
            if node in steps:
                for one in others:
                    yield from _shapes(one)
            yield from _made_by(steps, base)
        case Step(Drilled() as drilled, node):
            if node in steps:
                yield from drilled.bores
            yield from _made_by(steps, drilled.base)
        case Step(Again() as again, node):
            earlier = set(_made_by(steps, again.base))
            yield from _everywhere(earlier, again.layout) if node in steps else earlier
        case Step(inner):
            yield from _made_by(steps, inner)
        case Placed() | Patterned() | Mirrored():
            return
        case _:
            yield from _made_by(steps, part.base)
