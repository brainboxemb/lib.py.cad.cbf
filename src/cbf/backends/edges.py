"""Find the edges that a model chooses, by the names of the faces beside them.

Both programs name an edge after its two faces, and a face after the feature that made
it. A command holds such names as "F1:+z|F2:side", or "F1:+z" for all edges of a face.
The side of a box is four faces, with commas between them. "rounds" adds the faces that
a fillet or a chamfer made between them.

---
architecture: [ARCH-EDGE-01]
probes: [PROBE-EDGE-01, PROBE-EDGE-02, PROBE-EDGE-03]
"""

import math
from collections.abc import Callable, Iterator
from dataclasses import dataclass

from cbf import ir
from cbf.backends.plan import Finished, Placed, PlacedFace, shapes_in
from cbf.errors import InvalidModelError
from cbf.ir.values import Vector

_NORMALS: dict[str, Vector] = {
    "top": (0.0, 0.0, 1.0),
    "bottom": (0.0, 0.0, -1.0),
    "left": (-1.0, 0.0, 0.0),
    "right": (1.0, 0.0, 0.0),
    "front": (0.0, -1.0, 0.0),
    "back": (0.0, 1.0, 0.0),
}
_AROUND = ("front", "right", "back", "left")
_ROUNDS = "rounds"
_MARGIN = 1e-6


@dataclass(frozen=True)
class Edge:
    """An edge that the CAD program has at this moment."""

    key: str | int
    """How the program wants to receive it."""
    name: str
    points: tuple[Vector, ...]
    """Some points on it, such as its ends."""


@dataclass(frozen=True)
class Flush:
    """A flat face in the same plane as a chosen face, with the same outside.

    When two such faces become one, it keeps only one of the names.
    """

    name: str
    shape: Placed
    chosen: Placed
    """The shape of the chosen face."""

    def reaches(self, edges: list[Edge]) -> bool:
        """Tell whether the face with this name also covers the chosen shape."""
        return any(
            _contains(self.chosen, point) and not _contains(self.shape, point)
            for edge in edges
            if self.name in faces_beside(edge.name)
            for point in edge.points
        )


@dataclass(frozen=True)
class Search:
    """The edges to find just before a command runs."""

    choices: tuple[tuple[str, tuple[str, ...]], ...]
    """What the author wrote, and the names that belong to it."""
    flush: dict[str, tuple[Flush, ...]]
    """For the name of a chosen flat face: faces that may have become one with it."""
    tangent_chain: bool
    """Whether the model allows edges that run on smoothly from the chosen ones."""

    @property
    def names(self) -> list[list[str]]:
        """The names as plain data."""
        return [list(names) for _, names in self.choices]


def search(
    part: Finished,
    features: dict[Placed, str],
    side_name: Callable[[PlacedFace], str],
) -> Search:
    """Write the chosen faces with the names that a CAD program gives them.

    `features` has the feature that made each shape.
    """
    signs = dict(shapes_in(part.base))
    choices: list[tuple[str, tuple[str, ...]]] = []
    flush: dict[str, tuple[Flush, ...]] = {}

    def name(face: PlacedFace) -> str:
        return f"{features[face.shape]}:{side_name(face)}"

    def group(face: PlacedFace) -> str:
        singles = _single_faces(face)
        for single in singles:
            flush[name(single)] = tuple(
                Flush(name(other), other.shape, face.shape)
                for other in _flush_faces(single, signs)
            )
        has_rounds = face.with_rounds and len(singles) > 1
        return ",".join([*map(name, singles), *([_ROUNDS] if has_rounds else [])])

    for choice in part.edges:
        names = ("|".join(map(group, pair)) for pair in choice.pairs)
        choices.append((choice.text, tuple(names)))
    return Search(tuple(choices), flush, part.tangent_chain)


def find(wanted: Search, edges: list[Edge]) -> list[str | int]:
    """Return the keys of the chosen edges."""
    beside = {edge.key: faces_beside(edge.name) for edge in edges}
    present = set().union(*beside.values())

    def options(group: str) -> set[str]:
        names = set(group.split(","))
        has_rounds = _ROUNDS in names
        for face in tuple(names - {_ROUNDS}):
            others = wanted.flush.get(face, ())
            names |= {other.name for other in others if other.reaches(edges)}
        if has_rounds:
            names |= {face for face in present if _is_round(face, names)}
        return names

    found: dict[str | int, None] = {}
    for text, names in wanted.choices:
        pairs = [[options(group) for group in name.split("|")] for name in names]
        chosen = [
            key
            for key, faces in beside.items()
            if len(faces) == 2 and any(_matches(faces, pair) for pair in pairs)
        ]
        if not chosen:
            raise InvalidModelError(f"No edge found for {text}.")
        found.update(dict.fromkeys(chosen))
    return list(found)


def faces_beside(name: str) -> frozenset[str]:
    """Return the faces in the name of an edge, without the numbers of their pieces.

    A name can hold other names between brackets, as in F3:blend(F1:+z|F2:side). An
    edge with the same face on both sides, such as the seam of a cylinder, gives one.
    """
    if name.startswith("E{"):
        name = name[2:-1]
    faces, depth, is_piece = [""], 0, False
    for letter in name:
        depth += (letter in "([{") - (letter in ")]}")
        if depth == 0 and letter == "|":
            faces.append("")
            is_piece = False
            continue
        is_piece = is_piece or (depth == 0 and letter == "#")
        if not is_piece:
            faces[-1] += letter
    return frozenset(faces)


def made_at(face: str) -> frozenset[str]:
    """Return the two faces between which a fillet or a chamfer made this face."""
    kind, bracket, edge = face.partition(":")[2].partition("(")
    if bracket and kind in ("blend", "fillet", "chamfer"):
        return faces_beside(edge.removesuffix(")"))
    return frozenset()


def _is_round(face: str, names: set[str]) -> bool:
    """Tell whether a face was made at an edge between two of the named faces.

    So the round corners of a box belong to the side of the rounded box.
    """
    faces = made_at(face)
    return len(faces) == 2 and faces <= names


def _matches(faces: frozenset[str], pair: list[set[str]]) -> bool:
    one, other = faces
    if len(pair) == 1:
        return one in pair[0] or other in pair[0]
    first, second = pair
    return (one in first and other in second) or (one in second and other in first)


def _single_faces(face: PlacedFace) -> list[PlacedFace]:
    """Return the four faces around a box when its side is meant."""
    if isinstance(face.shape.solid, ir.Box) and face.side == "side":
        return [PlacedFace(face.shape, side) for side in _AROUND]
    return [face]


def _flush_faces(face: PlacedFace, signs: dict[Placed, int]) -> Iterator[PlacedFace]:
    """Give the faces of other shapes in the same plane, with the same outside."""
    plane = _plane(face, signs)
    if plane is None:
        return
    for shape in signs:
        for side in shape.solid.sides:
            other = PlacedFace(shape, side)
            there = _plane(other, signs)
            if shape != face.shape and there and math.dist(plane, there) < _MARGIN:
                yield other


def _plane(face: PlacedFace, signs: dict[Placed, int]) -> tuple[float, ...] | None:
    """Return the outside and a distance to the origin that fix a flat face."""
    normal = _NORMALS.get(face.side)
    if normal is None:
        return None
    solid, frame = face.shape.solid, face.shape.frame
    corner = tuple(a * b for a, b in zip(normal, solid.half_size, strict=True))
    direction = frame.direction(normal)
    distance = sum(a * b for a, b in zip(direction, frame.point(corner), strict=True))
    return (
        *(signs[face.shape] * value for value in direction),
        distance * signs[face.shape],
    )


def _contains(shape: Placed, point: Vector) -> bool:
    """Tell whether a point lies in or on a shape; only for shapes with flat faces."""
    x, y, z = shape.frame.local(point)
    solid = shape.solid
    half_x, half_y, half_z = solid.half_size
    if abs(z) > half_z + _MARGIN:
        return False
    match solid:
        case ir.Box():
            return abs(x) <= half_x + _MARGIN and abs(y) <= half_y + _MARGIN
        case ir.Cylinder():
            radius = half_x
        case ir.Cone():
            part = z / solid.height + 0.5
            radius = (solid.diameter * (1 - part) + solid.top_diameter * part) / 2
        case _:
            return False
    return math.hypot(x, y) <= radius + _MARGIN
