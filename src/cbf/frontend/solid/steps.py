"""Find the steps of a solid that an author wants to repeat.

A step is something on the timeline of the CAD program: a cut, a join, a fillet or a
chamfer. The author names it with what was cut or joined, with what the step made,
or with the definition of it.

---
architecture: [ARCH-PATTERN-01, ARCH-STEP-01]
"""

from collections.abc import Sequence
from typing import TYPE_CHECKING

from cbf import ir
from cbf.errors import InvalidModelError
from cbf.frontend.geometry import places_of
from cbf.frontend.solid.definitions import Definition

if TYPE_CHECKING:
    from cbf.frontend.solid.solid import Solid

type _Step = ir.Cut | ir.Join | ir.Fillet | ir.Chamfer | ir.Hole | ir.Repeat

_PASSED = (ir.Shell, ir.Draft)
"""What can be between two steps, and is not repeated itself."""


def steps_of(
    solid: "Solid",
    chosen: "Solid | Definition | Sequence[Solid | Definition]",
    method: str = "pattern",
    how: str = "Linear(4, x=20)",
) -> tuple[_Step, ...]:
    """Return the chosen steps in the order in which they were made.

    `method` and `how` are what the author uses, for the messages.

    ---
    rules: [PATTERN-07, PATTERN-08, MIRROR-05]
    """
    choices = list(chosen) if isinstance(chosen, list | tuple) else [chosen]
    if not choices or not all(_is_choice(one) for one in choices):
        raise InvalidModelError(
            f"Say what {method} repeats, as in plate.{method}(hole, {how}) or "
            f"plate.{method}([hole, beveled], {how})."
        )
    nodes = [
        one.find_in(solid.node) if isinstance(one, Definition) else one.node
        for one in choices
    ]
    made = _timeline(solid.node)
    found: list[_Step] = []
    for number, node in enumerate(nodes, 1):
        step = next((one for one in made if node in _names(one)), None)
        if step is None:
            which = f"Number {number} in the list" if len(nodes) > 1 else "This"
            raise InvalidModelError(
                f"{which} is not a step of this solid. Repeat what you cut from it or "
                "joined to it, or a hole, a fillet or a chamfer of it, before you move "
                "the solid or change the shape that you cut away."
            )
        found += [step, *step.steps] if isinstance(step, ir.Repeat) else [step]
    steps = tuple(one for one in reversed(made) if one in found)
    if isinstance(steps[0], ir.Fillet | ir.Chamfer):
        raise InvalidModelError(
            f"The steps of a {method} begin with a cut, a join or a hole. Add what "
            f"made the edge, as in plate.{method}([hole, beveled], {how})."
        )
    return steps


def places_after_first(layout: object) -> ir.Layout:
    """Return the places of a layout that begins where the first one already is.

    ---
    rules: [PATTERN-08]
    """
    places = places_of(layout)
    first = (0,) * (len(places.ways) if isinstance(places, ir.Grid) else 1)
    if getattr(places, "centered", False) or first in places.skip:
        raise InvalidModelError(
            "The first one is there already, so a pattern of a step begins there. "
            "Leave out centered=True, and do not skip the first place."
        )
    return places


def _is_choice(one: object) -> bool:
    return isinstance(getattr(one, "node", one), ir.Node | Definition)


def _timeline(node: ir.Node) -> list[_Step]:
    """Return the steps that made a solid, the last one first."""
    made: list[_Step] = []
    while True:
        match node:
            case ir.Cut(base, _) | ir.Join(base, _):
                made.append(node)
                node = base
            case ir.Fillet() | ir.Chamfer() | ir.Hole() | ir.Repeat():
                made.append(node)
                node = node.child
            case _ if isinstance(node, _PASSED):
                node = node.child
            case _:
                return made


def _names(step: _Step) -> tuple[ir.Node, ...]:
    """Return what the author can call a step."""
    match step:
        case ir.Cut(_, tool) | ir.Join(_, tool):
            return (step, tool)
    return (step,)
