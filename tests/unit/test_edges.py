"""The names of edges are read well, and a face is found after it became another one.

---
architecture: [ARCH-EDGE-01]
"""

import pytest

from cbf import Box, Edges, InvalidModelError, ir
from cbf.backends.edges import Edge, Made, find
from cbf.backends.mitcad import names as mitcad
from cbf.backends.mitcad.design import Design
from cbf.backends.plan import Placed, PlacedFace, place
from cbf.backends.solidcraft import names as solidcraft
from cbf.errors import BackendError
from cbf.ir.frame import Frame

BOX = Placed(ir.Box(6, 4, 2), Frame())
HOLE = Placed(ir.Cylinder(1, 9), Frame())
PIN = Placed(ir.Revolve(ir.Circle(1), "y"), Frame())
LINK = {"F1": Made(BOX), "F2": Made(HOLE), "F3": Made(PIN, {"l2": "rim", "c2": "rim"})}
RIM = PlacedFace(PIN, ir.face_of("rim"))
TOP, LEFT = PlacedFace(BOX, "top"), PlacedFace(BOX, "left")
FRONT, RIGHT = PlacedFace(BOX, "front"), PlacedFace(BOX, "right")
ROUND = PlacedFace(HOLE, "side")
LEFT_INSIDE = PlacedFace(BOX, "left", is_inside=True)


@pytest.mark.parametrize(
    ("read", "name", "faces"),
    [
        (solidcraft, "F1:+z|F2:side", {TOP, ROUND}),
        (solidcraft, "F1:+z#[F1:-x,F2:-x]|F1:-x", {TOP, LEFT}),
        (solidcraft, "F2:side", {ROUND}),
        (solidcraft, "F1:+z|F2:side~1", {TOP, ROUND}),
        (solidcraft, "F1:+z|F3:side:l2~2", {TOP, RIM}),
        (mitcad, "E{F1:top|F2:side0}", {TOP, ROUND}),
        (mitcad, "E{F1:side3|F1:top#0}", {LEFT, TOP}),
        (mitcad, "E{F2:side0|F2:side0}", {ROUND}),
        (mitcad, "E{F1:top|F3:side(c2[c1,c3])}", {TOP, RIM}),
        (solidcraft, "F1:+z|F9:inner(F1:-x)#[F2:side]", {TOP, LEFT_INSIDE}),
        (mitcad, "E{F9:offset_cap(F1:top)|F9:offset(F1:side3)#1}", {TOP, LEFT_INSIDE}),
    ],
)
def test_a_backend_turns_a_name_into_our_own_faces(read, name, faces):
    """Checks that both backends understand how their program writes the name of an
    edge, and know which of our faces lie beside it.

    ---
    given: >-
      names as the programs give them: plain, with the numbers of pieces, the seam of a
      cylinder, an edge that is there twice, the face of a segment with a name, and the
      inner rim of a hollow box.
    expect: the shape and the side of each face; a seam has only one.
    """
    assert read.sides_of(name, LINK, {}) == {frozenset({face}) for face in faces}


@pytest.mark.parametrize(
    ("read", "name"),
    [
        (solidcraft, "F1:+z|F9:blend(F1:+x|F1:-y)"),
        (mitcad, "E{F1:top|F9:fillet(E{F1:side0|F1:side1#0})}"),
        (mitcad, "E{F1:top|F9:chamfer(E{F1:side0|F1:side1})}"),
    ],
)
def test_a_backend_tells_between_which_faces_a_round_was_made(read, name):
    """Checks that a face that a fillet or a chamfer made is recognised by the two faces
    of the old edge.

    ---
    given: an edge between the top and a corner that was rounded or cut off.
    expect: the top, and a made face between the two sides of that corner.
    """
    ((made,),) = read.sides_of(name, LINK, {}) - {frozenset({TOP})}

    assert made.between == {frozenset({FRONT}), frozenset({RIGHT})}


FIRST = Box(20, 20, 10)
SECOND = Box(20, 20, 10).move(x=20)


def chosen(solid, names, merged=None):
    """Find the edges for a solid; F1 and F2 are the first and the second box."""
    part = place(solid.node)
    link = {"F1": Made(place(FIRST.node)), "F2": Made(place(SECOND.node))}
    edges = [
        Edge(name, solidcraft.sides_of(name, link, merged or {})) for name in names
    ]
    return find(part, edges)


def test_a_face_that_became_one_with_another_is_found_under_its_own_name():
    """Checks that an author can still choose the top of a box after it became one face
    with the top of the box beside it.

    ---
    given: >-
      the top of the second of two boxes side by side, when the CAD program says that it
      became one with the first top.
    expect: the edges of that new face, and not the edge below it.
    """
    solid = (FIRST + SECOND).fillet(1, Edges.around(SECOND.top))
    names = ["F1:+z|F1:-x", "F1:+z|F2:+x", "F1:-z|F2:+x"]

    assert chosen(solid, names, {"F1:+z": ["F2:+z"]}) == names[:2]


def test_a_face_that_did_not_become_one_is_not_taken():
    """Checks that the face of another box is not used in place of one that is gone.
    Only the CAD program may say that two faces became one.

    ---
    given: the same choice, but the CAD program does not say that they became one.
    expect: a refusal, because the top of the second box is gone.
    """
    solid = (FIRST + SECOND).fillet(1, Edges.around(SECOND.top))

    with pytest.raises(InvalidModelError, match="No edge found"):
        chosen(solid, ["F1:+z|F1:-x"])


def test_an_edge_in_two_choices_is_found_once():
    """Checks that choices may overlap, as when the author chooses a whole face and also
    one of its edges.

    ---
    given: two choices that share the edge between the top and the right side.
    expect: every edge once, because MitCAD refuses an edge that is named twice.
    """
    choices = Edges.around(FIRST.top), Edges.between(FIRST.top, FIRST.right)
    names = ["F1:+x|F1:+z", "F1:+z|F1:-x", "F1:+x|F1:+y"]

    assert chosen(FIRST.fillet(1, *choices), names) == names[:2]


def test_a_smooth_edge_is_only_refused_when_nothing_else_is_chosen():
    """Checks what happens when the CAD program says that an edge is smooth. A wide
    choice, such as every upright edge, may have smooth edges in it.

    ---
    given: all edges of the top of a box, of which one or both are smooth.
    expect: only the sharp edge, and a refusal when both are smooth.
    """
    part = place(FIRST.fillet(1, Edges.around(FIRST.top)).node)
    sides = [
        frozenset({frozenset({PlacedFace(place(FIRST.node), side)}) for side in pair})
        for pair in (("top", "left"), ("top", "right"))
    ]
    sharp, smooth = Edge("a", sides[0]), Edge("b", sides[1], is_smooth=True)

    assert find(part, [sharp, smooth]) == ["a"]
    with pytest.raises(InvalidModelError, match=r"Box.top\) is smooth"):
        find(part, [smooth])


class StubMitCad:
    """Gives the edges of a body in the parts that a test chooses."""

    def __init__(self, *parts):
        self.parts = list(parts)
        self.offsets = []

    def tool(self, name, document, query):
        self.offsets.append(query["offset"])
        offset, edges, total = self.parts.pop(0)
        return {"result": {"edges": edges, "offset": offset, "total": total}}


def test_mitcad_gives_the_edges_in_parts():
    """Checks that an edge after the first part can be chosen too.

    ---
    given: 47 edges, of which MitCAD gives 40 and then 7.
    expect: all 47 in their order, with a second question that starts at 40.
    """
    edges = [{"name": str(number)} for number in range(47)]
    session = StubMitCad((0, edges[:40], 47), (40, edges[40:], 47))

    assert Design(session, "D1").all_of("edges", "B1") == edges
    assert session.offsets == [0, 40]


@pytest.mark.parametrize(
    "second",
    [
        pytest.param((1, [], 3), id="nothing more"),
        pytest.param((0, [{}, {}], 3), id="the first part again"),
        pytest.param((1, [{}, {}, {}], 3), id="more than there are"),
    ],
)
def test_an_incomplete_answer_of_mitcad_is_an_error(second):
    """Checks that CBF never chooses from a part of the edges.

    ---
    given: one edge of three, and then an answer that does not fit.
    expect: an error that names the numbers, and no list.
    """
    session = StubMitCad((0, [{}], 3), second)

    with pytest.raises(BackendError, match="of the 3 edges of B1"):
        Design(session, "D1").all_of("edges", "B1")
