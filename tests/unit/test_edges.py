"""The names of edges are read well, and a face is found after it became another one.

---
architecture: [ARCH-EDGE-01]
"""

import pytest

from cbf import Box, Edges, InvalidModelError, ir
from cbf.backends.edges import Edge, find
from cbf.backends.frame import Frame
from cbf.backends.mitcad import names as mitcad
from cbf.backends.plan import Placed, PlacedFace, place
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
    assert read.sides_of(name, LINK, {}) == {frozenset({face}) for face in faces}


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
    ((made,),) = read.sides_of(name, LINK, {}) - {frozenset({TOP})}

    assert made.between == {frozenset({FRONT}), frozenset({RIGHT})}


FIRST = Box(20, 20, 10)
SECOND = Box(20, 20, 10).move(x=20)


def chosen(solid, names, merged=None):
    """Find the edges for a solid; F1 and F2 are the first and the second box."""
    part = place(solid.node)
    link = {"F1": place(FIRST.node), "F2": place(SECOND.node)}
    edges = [
        Edge(name, solidcraft.sides_of(name, link, merged or {})) for name in names
    ]
    return find(part, edges)


def test_a_face_that_became_one_with_another_is_found_under_its_own_name():
    """Test: the top of the second of two boxes side by side, when the CAD program says
    that it became one with the first top.
    Expect: the edges of that new face, and not the edge below it.
    """
    solid = (FIRST + SECOND).fillet(1, Edges.around(SECOND.top))
    names = ["F1:+z|F1:-x", "F1:+z|F2:+x", "F1:-z|F2:+x"]

    assert chosen(solid, names, {"F1:+z": ["F2:+z"]}) == names[:2]


def test_a_face_that_did_not_become_one_is_not_taken():
    """Test: the same choice, but the CAD program does not say that they became one.
    Expect: a refusal, because the top of the second box is gone.
    """
    solid = (FIRST + SECOND).fillet(1, Edges.around(SECOND.top))

    with pytest.raises(InvalidModelError, match="No edge found"):
        chosen(solid, ["F1:+z|F1:-x"])


def test_an_edge_in_two_choices_is_found_once():
    """Test: two choices that share the edge between the top and the right side.
    Expect: every edge once, because MitCAD refuses an edge that is named twice.
    """
    choices = Edges.around(FIRST.top), Edges.between(FIRST.top, FIRST.right)
    names = ["F1:+x|F1:+z", "F1:+z|F1:-x", "F1:+x|F1:+y"]

    assert chosen(FIRST.fillet(1, *choices), names) == names[:2]
