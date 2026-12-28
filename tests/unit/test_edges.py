"""The names of edges are read well, and a face is found after it became another one.

---
architecture: [ARCH-EDGE-01]
"""

import pytest

from cbf import Box, Edges, InvalidModelError
from cbf.backends import SolidCraft
from cbf.backends.edges import Edge, faces_beside, find
from cbf.backends.mitcad.arcs import points_on


@pytest.mark.parametrize(
    ("name", "faces"),
    [
        ("F1:+z|F2:side", {"F1:+z", "F2:side"}),
        ("E{F1:top|F2:side0}", {"F1:top", "F2:side0"}),
        ("F1:+z#[F1:-x,F2:-x]|F1:-x", {"F1:+z", "F1:-x"}),
        ("E{F1:side3|F1:top#0}", {"F1:side3", "F1:top"}),
        ("F1:+z|F3:blend(F1:+x|F1:+y)", {"F1:+z", "F3:blend(F1:+x|F1:+y)"}),
        ("E{F2:side0|F2:side0}", {"F2:side0"}),
        ("F2:side", {"F2:side"}),
    ],
)
def test_the_faces_are_read_from_the_name_of_an_edge(name, faces):
    """Test: names as both programs give them: plain, with numbers of pieces, with a
    fillet as one of the faces, and the seam of a cylinder.
    Expect: the names of the faces without the numbers; a seam has only one face.
    """
    assert faces_beside(name) == faces


def chosen(solid, edges):
    """Find the edges for the last command of a solid, as SolidCraft would name them."""
    search = SolidCraft().translate(solid.node)[-1].search
    return find(search, [Edge(name, name, points) for name, points in edges.items()])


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
