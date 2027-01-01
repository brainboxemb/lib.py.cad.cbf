"""How SolidCraft names faces and edges.

An edge is named after its two faces, as in F1:+z|F2:side. A seam has one face. When two
faces meet at two places, those edges end with ~1 and ~2. A face that was split has more
behind a #. One that a fillet or a chamfer made holds the name of the old edge, as
in F3:blend(F1:+x|F1:+y). One of a copy has the pattern and a number behind it, as in
F1:side@F2.1. The face behind a wall is F2:inner(F1:+x).

---
architecture: [ARCH-EDGE-01, ARCH-PATTERN-01, ARCH-SHELL-01]
probes:
  - PROBE-EDGE-01
  - PROBE-EDGE-02
  - PROBE-PATTERN-01
  - PROBE-SHELL-01
  - PROBE-LOFT-01
  - PROBE-WEDGE-01
  - PROBE-SKETCH-01
  - PROBE-HOLE-05
"""

import re
from typing import Any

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
from cbf.backends.plan import PlacedFace
from cbf.backends.solidcraft.patterns import place_of
from cbf.ir.closeness import same

_BOX_SIDES = {
    "+z": "top",
    "-z": "bottom",
    "-x": "left",
    "+x": "right",
    "-y": "front",
    "+y": "back",
}
_HOLE = re.compile(r"point:p(\d+):(\w+):(\w+)")
"""As in point:p1:csink:side:0 and point:p1:bore:base."""
_ENDS = {"top": "top", "end": "top", "start": "bottom"}


def sides_of(
    edge: str, shapes: dict[str, Known], merged: dict[str, list[str]]
) -> frozenset[Side]:
    """Read what lies beside an edge.

    `shapes` has the shape or the copies that each feature made, and `merged` the older
    names of a face that others became one with.
    """
    return frozenset(
        faces_of(name, shapes, merged)
        for name in split(re.sub(r"~\d+$", "", edge), "|")
    )


def faces_of(name: str, shapes: dict[str, Known], merged: dict[str, list[str]]) -> Side:
    """Read one face, which may be several that became one."""
    return frozenset(_face(one, shapes) for one in (name, *merged.get(name, ())))


def _face(name: str, shapes: dict[str, Known]) -> Face:
    first, *copies = (split(one, "#")[0] for one in split(name, "@"))
    face = _first(first, shapes)
    for copy in copies:
        feature, _, number = copy.partition(".")
        layout = shapes[feature]
        # In a pattern of a pattern it counts further than there are places. Then
        # MergedFaces finds the face by where it is.
        place = place_of(layout, int(number))
        if place not in layout.places:
            return MadeFace(name, frozenset())
        face = copied(face, layout, place)
    return face


def _first(name: str, shapes: dict[str, Known]) -> Face:
    """Read a face without what is behind it about copies and pieces."""
    feature, _, side = name.partition(":")
    made = shapes.get(feature)
    if isinstance(made, Made):  # A pattern of more shapes at once numbers its faces.
        shape = made.shape
        if isinstance(shape.solid, ir.Swept):
            if side in _ENDS:
                return PlacedFace(shape, _ENDS[side])
            return made.face_of(side.removeprefix("side:"), name)
        return PlacedFace(shape, _side(made, side))
    if isinstance(made, Holes) and (hole := _HOLE.match(side)):
        number, part, kind = hole.groups()
        return made.face_of(int(number) - 1, part, is_floor=kind == "base")
    kind, _, edge = side.partition("(")
    if kind == "inner":
        return inside_of(_face(edge.removesuffix(")"), shapes))
    if kind == "blend":
        return MadeFace(name, sides_of(edge.removesuffix(")"), shapes, {}))
    return MadeFace(name, frozenset())


def wedge_sides(faces: list[dict[str, Any]]) -> dict[str, str]:
    """Read the sides of a new wedge from where its faces look.

    SolidCraft numbers them, and the order depends on the sizes. The wedge narrows along
    Y, and we turn it later with that side up.

    ---
    probes: [PROBE-WEDGE-01]
    """
    return {
        face["name"].partition(":")[2]: _wedge_side(*face["plane_normal"])
        for face in faces
    }


def _wedge_side(x: float, y: float, z: float) -> str:
    if same(abs(y), 1):
        return "top" if y > 0 else "bottom"
    if abs(x) > abs(z):
        return "right" if x > 0 else "left"
    return "front" if z > 0 else "back"


def _side(made: Made, side: str) -> str:
    match made.shape.solid:
        case ir.Box():
            return _BOX_SIDES.get(side, side)
        case ir.TaperedBox():
            return made.segments[side]
        case ir.Torus():
            return "side"  # SolidCraft calls it face:0.
    return side
