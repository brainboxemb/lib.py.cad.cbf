"""Find the edges that a model chooses, by the faces beside them.

A face is always our own reference here: a placed shape and one of its sides. This
module only compares references. Which faces lie beside an edge, and which faces became
one, is what the CAD program tells its backend.

---
architecture: [ARCH-EDGE-01]
"""

from dataclasses import dataclass

from cbf.backends.plan import Finished, PlacedFace
from cbf.errors import InvalidModelError

_ENDS = ("top", "bottom")


@dataclass(frozen=True)
class MadeFace:
    """A face that no basic shape has, such as a round corner."""

    name: str
    """Only to tell it apart from other faces."""
    between: "frozenset[Side]"
    """What met where a fillet or a chamfer made it, when known."""


type Face = PlacedFace | MadeFace
type Side = frozenset[Face]
"""What lies on one side of an edge: one face, or several that became one."""


@dataclass(frozen=True)
class Edge:
    """An edge that the CAD program has at this moment."""

    key: str | int
    """How the program wants to receive it."""
    sides: frozenset[Side]
    """Only one when the same face lies on both sides."""


def find(part: Finished, edges: list[Edge]) -> list[str | int]:
    """Return the keys of the edges that a fillet or a chamfer has to change.

    ---
    rules: [EDGE-01, EDGE-05]
    """
    found: dict[str | int, None] = {}
    for choice in part.edges:
        pairs = [[_options(face, edges) for face in pair] for pair in choice.pairs]
        chosen = [
            edge.key
            for edge in edges
            if len(edge.sides) == 2 and any(_matches(edge, pair) for pair in pairs)
        ]
        if not chosen:
            raise InvalidModelError(f"{part.source}: No edge found for {choice.text}.")
        found.update(dict.fromkeys(chosen))
    return list(found)


def _options(chosen: PlacedFace, edges: list[Edge]) -> set[Face]:
    """Return every face that a chosen face stands for in the solid as it is now."""
    present = {face for edge in edges for side in edge.sides for face in side}
    faces: set[Face] = {PlacedFace(chosen.shape, chosen.side)}
    if chosen.side == "side":
        faces |= {
            face
            for face in present
            if isinstance(face, PlacedFace)
            and face.shape == chosen.shape
            and face.side not in _ENDS
        }
    if chosen.with_rounds:
        faces |= {
            face
            for face in present
            if isinstance(face, MadeFace)
            and face.between
            and all(faces & one for one in face.between)
        }
    return faces


def _matches(edge: Edge, pair: list[set[Face]]) -> bool:
    one, other = edge.sides
    if len(pair) == 1:
        return bool(one & pair[0] or other & pair[0])
    first, second = pair
    return bool((one & first and other & second) or (one & second and other & first))
