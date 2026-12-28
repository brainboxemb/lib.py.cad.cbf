"""Find the edges that a model chooses, by the faces beside them.

A face is always our own reference here: a placed shape and one of its sides. Each
backend remembers which name of its CAD program belongs to which shape, and tells with
our references which faces lie beside each edge.

---
architecture: [ARCH-EDGE-01]
"""

import math
from collections.abc import Iterator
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
_MARGIN = 1e-6


@dataclass(frozen=True)
class MadeFace:
    """A face that no basic shape has, such as a round corner."""

    name: str
    """Only to tell it apart from other faces."""
    between: "frozenset[Face]"
    """The two faces that met where a fillet or a chamfer made it, when known."""


type Face = PlacedFace | MadeFace


@dataclass(frozen=True)
class Edge:
    """An edge that the CAD program has at this moment."""

    key: str | int
    """How the program wants to receive it."""
    faces: frozenset[Face]
    """The faces beside it; only one when the same face lies on both sides."""
    points: tuple[Vector, ...]
    """Some points on it, such as its ends."""


def find(part: Finished, edges: list[Edge]) -> list[str | int]:
    """Return the keys of the edges that a fillet or a chamfer has to change.

    ---
    rules: [EDGE-01, EDGE-05]
    """
    signs = dict(shapes_in(part.base))
    found: dict[str | int, None] = {}
    for choice in part.edges:
        pairs = [
            [_options(face, edges, signs) for face in pair] for pair in choice.pairs
        ]
        chosen = [
            edge.key
            for edge in edges
            if len(edge.faces) == 2 and any(_matches(edge, pair) for pair in pairs)
        ]
        if not chosen:
            raise InvalidModelError(f"{part.source}: No edge found for {choice.text}.")
        found.update(dict.fromkeys(chosen))
    return list(found)


def _options(
    chosen: PlacedFace, edges: list[Edge], signs: dict[Placed, int]
) -> set[Face]:
    """Return every face that a chosen face stands for in the solid as it is now.

    When two flush faces became one, the program keeps the name of one of them. So a
    flush face counts too, but only when it really reaches over the chosen shape.
    """
    faces: set[Face] = set(_single_faces(chosen))
    for single in tuple(faces):
        for other in _flush_faces(single, signs):
            if _reaches(other, chosen.shape, edges):
                faces.add(other)
    if chosen.with_rounds:
        present = frozenset().union(*(edge.faces for edge in edges))
        faces |= {
            face
            for face in present
            if isinstance(face, MadeFace) and face.between and face.between <= faces
        }
    return faces


def _reaches(face: PlacedFace, shape: Placed, edges: list[Edge]) -> bool:
    """Tell whether a face goes on over another shape than its own."""
    return any(
        _contains(shape, point) and not _contains(face.shape, point)
        for edge in edges
        if face in edge.faces
        for point in edge.points
    )


def _matches(edge: Edge, pair: list[set[Face]]) -> bool:
    one, other = edge.faces
    if len(pair) == 1:
        return one in pair[0] or other in pair[0]
    first, second = pair
    return (one in first and other in second) or (one in second and other in first)


def _single_faces(face: PlacedFace) -> list[PlacedFace]:
    """Return the four faces around a box when its side is meant."""
    is_around = isinstance(face.shape.solid, ir.Box) and face.side == "side"
    sides = _AROUND if is_around else (face.side,)
    return [PlacedFace(face.shape, side) for side in sides]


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
