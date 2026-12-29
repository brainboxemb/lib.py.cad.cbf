"""A hole becomes a node, and that becomes commands.

---
api: [API-HOLE, API-DRILL-POINT, API-COUNTERSINK, API-COUNTERBORE]
architecture: [ARCH-HOLE-01]
rules: [HOLE-01, HOLE-03]
"""

import math

import pytest

from cbf import (
    Box,
    Counterbore,
    DrillPoint,
    InvalidModelError,
    Linear,
    Plane,
    ir,
)
from cbf.backends import MitCad, SolidCraft


def last(solid, backend, **options):
    """Return the last command that a backend sends for a solid."""
    return backend(**options).translate(solid.node)[-1].params


def test_one_point_is_the_same_as_a_list_with_one_point():
    """Checks that an author does not need a list for one hole.

    ---
    given: a hole at a point, and one at a list with that point.
    expect: the same tree.
    """
    plate = Box(60, 40, 10)

    one = plate.hole(plate.top, d=5, at=(10, 0))

    assert one.node == plate.hole(plate.top, d=5, at=[(10, 0)]).node
    assert one.node.points == ((10.0, 0.0),)


def test_both_programs_are_told_how_the_bottom_is():
    """Checks that CBF does not leave the bottom to the programs, because without a word
    SolidCraft makes it flat and MitCAD makes a point.

    ---
    given: a hole of 6 deep, flat and with a point of 135 degrees.
    expect: a type in SolidCraft, and flat or an angle in radians in MitCAD.
    """
    plate = Box(60, 40, 10)
    flat = plate.hole(plate.top, d=5, depth=6)
    pointed = plate.hole(plate.top, d=5, depth=6, bottom=DrillPoint(135))

    assert last(flat, SolidCraft)["type"] == "simple"
    assert last(flat, MitCad)["def"]["flat"] is True
    assert last(pointed, SolidCraft)["type"] == "drilled"
    assert last(pointed, SolidCraft)["tip_angle"] == 135
    assert last(pointed, MitCad)["def"]["tip_angle"] == pytest.approx(math.radians(135))


def test_every_length_of_a_hole_has_the_unit_of_the_backend():
    """Checks that the places and the head are converted too, and not only the sizes of
    the hole itself.

    ---
    given: a hole with a counterbore in centimeters.
    expect: every length ten times as large, in millimeters.
    """
    plate = Box(6, 4, 1)
    head = Counterbore(1, depth=0.4)
    model = plate.hole(plate.top, d=0.5, at=(2, 1), depth=0.6, head=head)

    hole = SolidCraft(units="cm").plan(model.node)

    assert (hole.diameter, hole.depth) == (5, 6)
    assert hole.head == ir.Counterbore(10, 4)
    assert hole.places == [[20, 10, 5]]


def test_a_mirrored_hole_gets_a_real_plane():
    """Checks that the points move with the plane when a mirror image is turned back.

    ---
    given: a plate with a hole at (20, 5), mirrored about YZ.
    expect: >-
      the plan of the image puts the hole at x=-20, on a plane that is no image.
    """
    plate = Box(60, 40, 10)
    image = plate.hole(plate.top, d=5, at=(20, 5)).mirror(Plane.YZ)

    hole = SolidCraft().plan(image.node).image

    assert not hole.frame.is_mirrored
    assert hole.places == [[-20, 5, 5]]
    assert hole.frame.direction((0, 0, 1)) == (0, 0, 1)


def test_a_face_that_is_not_there_is_refused():
    """Checks that a hole finds its face as a fillet does: the shape must be in the
    solid, at that place.

    ---
    given: a hole in a plate, with the face of another plate.
    expect: an error that says so, before a CAD program starts.
    """
    plate = Box(60, 40, 10)
    other = Box(9, 9, 9)

    with pytest.raises(InvalidModelError, match="not in this solid"):
        MitCad().translate(plate.hole(other.top, d=5).node)


def test_the_face_of_a_pattern_is_refused():
    """Checks that a pattern has no single face to drill in.

    ---
    given: two pins in a row, and a hole in their top.
    expect: an error that asks for one flat face.
    """
    pins = Box(9, 9, 9).pattern(Linear(2, x=20))

    with pytest.raises(InvalidModelError, match="one flat face"):
        pins.hole(pins.top, d=5)
