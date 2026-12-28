"""The names of edges are read well, and a face is found after it became another one.

---
architecture: [ARCH-EDGE-01]
"""

import pytest

from cbf import Box, Edges, InvalidModelError, ir
from cbf.backends.edges import Edge, find
from cbf.backends.frame import Frame
from cbf.backends.mitcad import names as mitcad
from cbf.backends.mitcad.arcs import points_on
from cbf.backends.plan import Placed, PlacedFace, place, shapes_in
from cbf.backends.solidcraft import names as solidcraft

BOX = Placed(ir.Box(6, 4, 2), Frame())
HOLE = Placed(ir.Cylinder(1, 9), Frame())
LINK = {"F1": BOX, "F2": HOLE}
TOP, LEFT = PlacedFace(BOX, "top"), PlacedFace(BOX, "left")
FRONT, RIGHT = PlacedFace(BOX, "front"), PlacedFace(BOX, "right")
ROUND = PlacedFace(HOLE, "side")


@pytest.mark.parametrize(
    ("read", "name", "faces"),
    [
        (solidcraft, "F1:+z|F2:side", {TOP, ROUND}),
        (solidcraft, "F1:+z#[F1:-x,F2:-x]|F1:-x", {TOP, LEFT}),
        (solidcraft, "F2:side", {ROUND}),
        (mitcad, "E{F1:top|F2:side0}", {TOP, ROUND}),
        (mitcad, "E{F1:side3|F1:top#0}", {LEFT, TOP}),
        (mitcad, "E{F2:side0|F2:side0}", {ROUND}),
    ],
)
def test_a_backend_turns_a_name_into_our_own_faces(read, name, faces):
    """Test: names as the programs give them: plain, with the numbers of pieces, and
    the seam of a cylinder.
    Expect: the shape and the side of each face; a seam has only one.
    """
    assert read.faces_beside(name, LINK) == faces


@pytest.mark.parametrize(
    ("read", "name"),
    [
        (solidcraft, "F1:+z|F3:blend(F1:+x|F1:-y)"),
        (mitcad, "E{F1:top|F3:fillet(E{F1:side0|F1:side1#0})}"),
        (mitcad, "E{F1:top|F3:chamfer(E{F1:side0|F1:side1})}"),
    ],
)
def test_a_backend_tells_between_which_faces_a_round_was_made(read, name):
    """Test: an edge between the top and a corner that was rounded or cut off.
    Expect: the top, and a made face between the two sides of that corner.
    """
    (made,) = read.faces_beside(name, LINK) - {TOP}

    assert made.between == {FRONT, RIGHT}


def chosen(solid, edges):
    """Find the edges for a solid; `edges` has names as SolidCraft gives them."""
    part = place(solid.node)
    link = {f"F{n}": shape for n, (shape, _) in enumerate(shapes_in(part.base), 1)}
    return find(
        part,
        [
            Edge(name, solidcraft.faces_beside(name, link), points)
            for name, points in edges.items()
        ],
    )


FIRST = Box(20, 20, 10)
SECOND = Box(20, 20, 10).move(x=20)


def test_a_face_that_became_one_with_a_flush_face_is_found():
    """Test: the top of the second of two boxes side by side, when the CAD program knows
    only the name of the first top, and that face runs on over the second box.
    Expect: the edges of that face.
    """
    solid = (FIRST + SECOND).fillet(1, Edges.around(SECOND.top))
    edges = {
        "F1:+z|F1:-x": ((-10, -10, 5), (-10, 10, 5)),
        "F1:+z|F2:+x": ((30, -10, 5), (30, 10, 5)),
    }

    assert chosen(solid, edges) == list(edges)


def test_a_flush_face_that_stays_on_its_own_shape_is_not_taken():
    """Test: the same choice, but the face of the first box ends where that box ends.
    Expect: a refusal, because the top of the second box is gone.
    """
    solid = (FIRST + SECOND).fillet(1, Edges.around(SECOND.top))
    edges = {"F1:+z|F1:+x": ((10, -10, 5), (10, 10, 5))}

    with pytest.raises(InvalidModelError, match="No edge found"):
        chosen(solid, edges)


def test_an_edge_in_two_choices_is_found_once():
    """Test: two choices that share the edge between the top and the right side.
    Expect: every edge once, because MitCAD refuses an edge that is named twice.
    """
    choices = Edges.around(FIRST.top), Edges.between(FIRST.top, FIRST.right)
    edges = {"F1:+x|F1:+z": (), "F1:+z|F1:-x": (), "F1:+x|F1:+y": ()}

    assert chosen(FIRST.fillet(1, *choices), edges) == ["F1:+x|F1:+z", "F1:+z|F1:-x"]


def test_the_middle_of_an_arc_follows_from_its_length():
    """Test: a quarter circle around Z, from (4, 0) to (0, 4).
    Expect: a middle point at 45 degrees.
    """
    arc = {
        "curve": "circle",
        "start": [4, 0, 1],
        "end": [0, 4, 1],
        "center": [0, 0, 1],
        "normal": [0, 0, 1],
        "radius": 4,
        "length": 4 * 3.141592653589793 / 2,
    }

    _, middle, _ = points_on(arc)

    assert middle == pytest.approx((4 * 0.5**0.5, 4 * 0.5**0.5, 1))
