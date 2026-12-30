"""The faces of a draft and a wedge are found, and a frame is seen from another one.

---
architecture: [ARCH-TAPER-01]
"""

import pytest

from cbf import Box, InvalidModelError, TaperedBox, this
from cbf.backends.edges import Edge, Made
from cbf.backends.mitcad import names as mitcad
from cbf.backends.plan import PlacedFace, place
from cbf.backends.solidcraft import names as solidcraft
from cbf.backends.tilting import find_tilted
from cbf.ir.frame import Frame, rotation_matrix

BLOCK = Box(60, 40, 20)
WEDGE = Made(place(TaperedBox(60, 40, 20, top_length=40, top_width=20).node))


def tilted(fixed, points, is_smooth=False):
    """Tilt the right side; its edge with the top runs between the points."""
    part = place(BLOCK.draft(5, this.right, fixed=fixed).node)
    link = {"F1": Made(place(BLOCK.node))}
    faces = {name: solidcraft.faces_of(name, link, {}) for name in ("F1:+x", "F1:+z")}
    beside = solidcraft.sides_of("F1:+x|F1:+z", link, {})
    return find_tilted(part, faces, [Edge(1, beside, is_smooth, points)])


@pytest.mark.parametrize(
    ("fixed", "z", "direction"), [(BLOCK.bottom, 10, 1), (BLOCK.top, -10, -1)]
)
def test_the_direction_goes_from_the_fixed_face_to_the_tilted_one(fixed, z, direction):
    """Checks that a positive angle always takes material away. So the direction
    must point to the faces, also when the fixed face looks the other way.

    ---
    given: the bottom and the top as the fixed face, and an edge at the other end.
    expect: only the right side is tilted, with the direction up and down.
    """
    names, away = tilted(fixed, ((30, -20, z), (30, 20, z)))

    assert names == ["F1:+x"]
    assert away == (0, 0, direction)


def test_a_smooth_edge_with_a_face_that_stays_is_refused():
    """Checks the case in which MitCAD would leave out a round edge without an error.

    ---
    given: a smooth edge between the right side and the top.
    expect: a refusal that tells the right order.
    """
    with pytest.raises(InvalidModelError, match="use draft before you round"):
        tilted(BLOCK.bottom, ((30, -20, 10), (30, 20, 10)), is_smooth=True)


def test_a_wedge_is_read_by_the_direction_of_its_faces():
    """Checks that the numbers of SolidCraft do not matter, because they depend on the
    sizes. The wedge narrows along Y, and lies on its back until we turn it.

    ---
    given: three faces with a number and a direction.
    expect: the narrow end is the top, and the face along Z looks to the front.
    """
    faces = [
        {"name": "F1:face:4", "plane_normal": [0.0, 1.0, 0.0]},
        {"name": "F1:face:5", "plane_normal": [0.0, 0.45, 0.89]},
        {"name": "F1:face:1", "plane_normal": [-0.89, 0.45, 0.0]},
    ]

    assert solidcraft.wedge_sides(faces) == {
        "face:4": "top",
        "face:5": "front",
        "face:1": "left",
    }


@pytest.mark.parametrize(
    ("name", "side"),
    [
        ("F1:start(r{c5,c6})", "bottom"),
        ("F1:end(r{c5,c6})", "top"),
        ("F1:side(c5[c8,c6])", "front"),
        ("F1:side(c8[c7,c5])#1", "left"),
    ],
)
def test_the_loft_of_a_tapered_box_has_the_faces_of_a_box(name, side):
    """Checks that MitCAD shows the same faces, though it goes between two rectangles.

    ---
    given: names as MitCAD gives them, also of a piece.
    expect: the side of the tapered box.
    """
    found = mitcad.faces_of([name], {"F1": WEDGE})

    assert found == {PlacedFace(WEDGE.shape, side)}


def test_a_frame_that_is_seen_from_another_one_comes_back_inside_it():
    """Checks that both ways fit, because a loft holds where the second plane is, seen
    from the first.

    ---
    given: two frames with other places and rotations.
    expect: the first one again.
    """
    one = Frame(rotation_matrix((30.0, 0.0, 0.0)), (1.0, 2.0, 3.0))
    other = Frame(rotation_matrix((0.0, 90.0, 20.0)), (4.0, 5.0, 6.0))

    back = other.inside(one.seen_from(other))

    assert back.origin == pytest.approx(one.origin)
    assert back.rotation[2] == pytest.approx(one.rotation[2])
    assert not one.is_parallel(other)
    assert one.is_parallel(one.moved((7.0, 0.0, 2.0)))
