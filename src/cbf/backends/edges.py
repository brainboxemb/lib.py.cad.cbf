"""Find the edges that a model chooses, by the faces beside them.

A face is always our own reference here: a placed shape and one of its sides. This
module only compares references. Which faces lie beside an edge, and which faces became
one, is what the CAD program tells its backend.

---
architecture: [ARCH-EDGE-01, ARCH-SHELL-01]
complexity: medium
reason: What a face is stands beside how a choice is compared with it.
"""

from dataclasses import dataclass, field, replace

from cbf import ir
from cbf.backends.plan import (
    ChosenFace,
    Finished,
    Hollow,
    Layout,
    Place,
    Placed,
    PlacedFace,
    growing,
)
from cbf.errors import InvalidModelError, NotSupportedError
from cbf.ir.values import Vector

_ENDS = ("top", "bottom")


@dataclass(frozen=True)
class Made:
    """What one feature of the CAD program made: the link with our own shapes."""

    shape: Placed
    segments: dict[str, str] = field(default_factory=dict)
    """For a sketch: the name that the author gave to a segment, by the id that the
    curve has in the program. For a wedge: the side, by the number of the face."""

    def face_of(self, curve: str, name: str) -> PlacedFace:
        """Return the face that a curve made; without a name of the author, it keeps
        the name that the program gives it."""
        named = self.segments.get(curve)
        return PlacedFace(self.shape, ir.face_of(named) if named else name)


@dataclass(frozen=True)
class Holes:
    """What one hole command of the CAD program made: the wall of every hole."""

    bores: tuple[Placed, ...]

    def face_of(self, number: int, part: str, is_floor: bool) -> PlacedFace:
        """Return a face of one hole. Its side is every face that is not a floor."""
        return PlacedFace(self.bores[number], "bottom" if is_floor else part)


type Known = Made | Holes | Layout
"""What a backend remembers of a feature, to read the names of its faces."""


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


def copied(face: Face, layout: Layout, place: Place) -> Face:
    """Return the same face of a copy in a pattern.

    ---
    architecture: [ARCH-PATTERN-01]
    """
    if isinstance(face, PlacedFace):
        frame = layout.put(face.shape.frame, place)
        return replace(face, shape=replace(face.shape, frame=frame))
    between = frozenset(
        frozenset(copied(one, layout, place) for one in side) for side in face.between
    )
    return MadeFace(f"{face.name} at {place}", between)


def inside_of(face: Face) -> Face:
    """Return the face behind this one, after the solid was made hollow.

    ---
    architecture: [ARCH-SHELL-01]
    """
    if isinstance(face, PlacedFace):
        return replace(face, is_inside=True)
    between = frozenset(
        frozenset(inside_of(one) for one in side) for side in face.between
    )
    return MadeFace(f"inside {face.name}", between)


@dataclass(frozen=True)
class Edge:
    """An edge that the CAD program has at this moment."""

    key: str | int
    """How the program wants to receive it."""
    sides: frozenset[Side]
    """Only one when the same face lies on both sides."""
    is_smooth: bool = False
    """Whether its faces run on into each other, so there is nothing to change."""
    points: tuple[Vector, ...] = ()
    """Some points on it, when they are needed."""


def find(part: Finished, edges: list[Edge]) -> list[str | int]:
    """Return the keys of the edges that a fillet or a chamfer has to change.

    ---
    rules: [EDGE-01, EDGE-05, EDGE-07]
    """
    found: dict[str | int, None] = {}
    present = {face for edge in edges for side in edge.sides for face in side}
    for choice in part.edges:
        pairs = [[_options(face, present) for face in pair] for pair in choice.pairs]
        chosen = [
            edge
            for edge in edges
            if len(edge.sides) == 2 and any(_matches(edge, pair) for pair in pairs)
        ]
        if not chosen:
            raise InvalidModelError(f"{part.source}: No edge found for {choice.text}.")
        _refuse_growing(part, choice.text, chosen)
        sharp = [edge.key for edge in chosen if not edge.is_smooth]
        if not sharp:
            raise InvalidModelError(
                f"{part.source}: {choice.text} is smooth, because its faces run on "
                "into each other. There is nothing to round or cut off."
            )
        found.update(dict.fromkeys(sharp))
    return list(found)


def _refuse_growing(part: Finished, text: str, chosen: list[Edge]) -> None:
    """Refuse edges of copies whose number follows a parameter.

    The program gets a list of the edges that there are now.

    ---
    rules: [PARAMETER-05]
    """
    shapes = growing(part.base)
    if shapes and any(_is_of(side, shapes) for one in chosen for side in one.sides):
        raise NotSupportedError(
            f"{part.source}: The number of edges of {text} follows a parameter, and "
            f"this {part.operation} would only have those that there are now. Make it "
            "on the first one, and repeat that step along, as in "
            "plate.pattern([hole, beveled], Linear(count, x=20))."
        )


def _is_of(side: "Side", shapes: set[Placed]) -> bool:
    """Tell whether a face is of one of these shapes, or was made at one of them."""
    return any(
        face.shape in shapes
        if isinstance(face, PlacedFace)
        else any(_is_of(one, shapes) for one in face.between)
        for face in side
    )


def find_open(part: Hollow, faces: dict[str, Side]) -> list[str]:
    """Return the names of the faces that are taken away when a solid is made hollow.

    `faces` has every face of the solid, by the name that the program gives it.

    ---
    rules: [SHELL-02]
    """
    found: dict[str, None] = {}
    for chosen in part.open:
        names, _ = names_of(chosen, faces)
        if not names:
            raise InvalidModelError(
                f"{part.source}: {nothing_left(chosen)}, so it cannot be open."
            )
        found.update(dict.fromkeys(names))
    return list(found)


def names_of(chosen: ChosenFace, faces: dict[str, Side]) -> tuple[list[str], set[Face]]:
    """Return the names that the program has for a chosen face, and what it stands for.

    A face that was split has more than one name, and one that is gone has none.
    """
    options = _options(chosen, {face for side in faces.values() for face in side})
    return [name for name, side in faces.items() if side & options], options


def nothing_left(chosen: ChosenFace) -> str:
    """Say that a chosen face is gone."""
    shape = type(chosen.shapes[0].solid).__name__
    return f"Nothing is left of the {chosen.side} of this {shape}"


def _options(chosen: ChosenFace, present: set[Face]) -> set[Face]:
    """Return every face that a chosen face stands for in the solid as it is now."""
    shapes, is_inside = set(chosen.shapes), chosen.is_inside
    faces: set[Face] = {PlacedFace(one, chosen.side, is_inside) for one in shapes}
    if chosen.side == "side":
        faces |= {
            face
            for face in present
            if isinstance(face, PlacedFace)
            and face.shape in shapes
            and face.is_inside == is_inside
            and face.side not in _ENDS
        }
    if chosen.with_rounds:
        faces |= rounds_between(faces, present)
    return faces


def rounds_between(faces: set[Face], present: set[Face]) -> set[Face]:
    """Return what a fillet or a chamfer made where two of these faces met."""
    return {
        face
        for face in present
        if isinstance(face, MadeFace)
        and face.between
        and all(faces & one for one in face.between)
    }


def _matches(edge: Edge, pair: list[set[Face]]) -> bool:
    one, other = edge.sides
    if len(pair) == 1:
        return bool(one & pair[0] or other & pair[0])
    first, second = pair
    return bool((one & first and other & second) or (one & second and other & first))
