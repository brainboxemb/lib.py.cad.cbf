"""How MitCAD names faces and edges.

An edge is named after its two faces, as in E{F1:top|F2:side0}. A seam has the same face
twice. A face that was split has a number behind a #, and one that a fillet or a chamfer
made holds the name of the old edge, as in F3:fillet(E{F1:side0|F1:side1}). The
name of a copy is around that of the first one, as in F2:inst1(F1:side0). The face
behind a wall is F2:offset(F1:side0), and what is left of an open face is
F2:offset_cap(F1:top).

---
architecture: [ARCH-EDGE-01, ARCH-PATTERN-01, ARCH-SHELL-01]
probes:
  - PROBE-EDGE-03
  - PROBE-FILLET-02
  - PROBE-PATTERN-02
  - PROBE-SHELL-02
  - PROBE-LOFT-02
  - PROBE-SKETCH-02
  - PROBE-HOLE-02
"""

import re
from collections.abc import Iterable

from cbf import ir
from cbf.backends.brackets import split
from cbf.backends.edges import (
    Face,
    Holes,
    Known,
    Made,
    MadeFace,
    Side,
    copied,
    inside_of,
)
from cbf.backends.mitcad.patterns import place_of
from cbf.backends.plan import ChosenFace, PlacedFace

_BOX_SIDES = {"side0": "front", "side1": "right", "side2": "back", "side3": "left"}
_LINES = {"c5": "front", "c6": "right", "c7": "back", "c8": "left"}
"""The sides of a tapered box, by the lines that we draw under it. The points of that
rectangle have the first four numbers."""
_ENDS = {"end": "top", "start": "bottom"}
_HOLE = re.compile(r"hole(\d+)\.(\w+)")
"""As in hole0.wall and hole0.cbore_floor."""
_COPY = re.compile(r"(\w+):inst(\d+)\((.*)\)")
_WALL = re.compile(r"\w+:(offset|offset_cap)\((.*)\)")
_MADE = re.compile(r"\w+:(fillet|chamfer)\((.*)\)")


def sides_of(
    edge: str, shapes: dict[str, Known], merged: dict[str, list[str]]
) -> frozenset[Side]:
    """Read what lies beside an edge.

    `shapes` has the shape or the copies that each feature made, and `merged` all names
    of a face that several faces became.
    """
    return frozenset(
        faces_of((name, *merged.get(name, ())), shapes)
        for name in split(edge.removeprefix("E{").removesuffix("}"), "|")
    )


def faces_of(names: Iterable[str], shapes: dict[str, Known]) -> Side:
    """Read one face, which has several names when several faces became one."""
    return frozenset(_face(name, shapes) for name in names)


def is_face(name: str, chosen: ChosenFace, shapes: dict[str, Known]) -> bool:
    """Tell whether a name in MitCAD is for the face that the author chose."""
    face = _face(name, shapes)
    side, is_inside = chosen.side, chosen.is_inside
    faces = {PlacedFace(shape, side, is_inside) for shape in chosen.shapes}
    return face in faces


def is_behind_wall(name: str) -> bool:
    """Tell whether a face is inside a hollow solid."""
    return ":offset(" in name


def is_from_outside(name: str, feature: str) -> bool:
    """Tell whether a feature made this face of an edge between two outer faces."""
    return name.startswith(f"{feature}:") and ":offset" not in name


def _face(name: str, shapes: dict[str, Known]) -> Face:
    name = split(name, "#")[0]
    if copy := _COPY.fullmatch(name):
        feature, number, first = copy.groups()
        layout = shapes[feature]
        return copied(_face(first, shapes), layout, place_of(layout, int(number)))
    if wall := _WALL.fullmatch(name):
        kind, outside = wall.groups()
        face = _face(outside, shapes)
        return inside_of(face) if kind == "offset" else face
    feature, _, side = name.partition(":")
    made = shapes.get(feature)
    if isinstance(made, Holes) and (hole := _HOLE.match(side)):
        number, part = hole.groups()
        return made.face_of(int(number), part, is_floor="floor" in part)
    if isinstance(made, Made):
        shape = made.shape
        if isinstance(shape.solid, ir.Swept):
            kind, _, curve = side.partition("(")
            if kind in _ENDS:
                return PlacedFace(shape, _ENDS[kind])
            return made.face_of(curve.partition("[")[0], name)
        return PlacedFace(shape, _side(shape.solid, side))
    finish = _MADE.fullmatch(name)
    return MadeFace(name, sides_of(finish[2], shapes, {}) if finish else frozenset())


def _side(solid: ir.Basic, side: str) -> str:
    if isinstance(solid, ir.TaperedBox):
        kind, _, curve = side.partition("(")
        return _ENDS.get(kind) or _LINES.get(curve.partition("[")[0], side)
    if isinstance(solid, ir.Box):
        return _BOX_SIDES.get(side, side)
    return "side" if side == "side0" else side
