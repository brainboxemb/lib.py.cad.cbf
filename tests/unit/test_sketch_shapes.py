"""The 2D shapes with a few sizes become commands.

---
api: [API-SLOT, API-ELLIPSE, API-POLYGON, API-RECTANGLE]
architecture: [ARCH-SKETCH-01]
rules: [SHAPE-01]
"""

import pytest

from cbf import Ellipse, Plane, Rectangle, RegularPolygon, Sketch, Slot
from cbf.backends import MitCad, SolidCraft


def drawn(shape, backend):
    """Return what the backend sends to draw a shape."""
    with Sketch(Plane.XY) as sketch:
        shape.copy()
    commands = backend().translate(sketch.extrude(5).node)
    return [one for one in commands if one.name.startswith("sketch.")]


@pytest.mark.parametrize(
    ("ellipse", "end"),
    [(Ellipse(60, 30), [30, 0]), (Ellipse(30, 60), [0, 30])],
)
def test_the_longest_axis_of_an_ellipse_goes_first(ellipse, end):
    """Checks that both programs get the longest axis as the major one, whichever of
    the two sizes that is.

    ---
    given: an ellipse that is longer along x, and one that is longer along y.
    expect: the end of the axis of 60, and half of 30.
    """
    solidcraft = drawn(ellipse, SolidCraft)[1].params
    (mitcad,) = drawn(ellipse, MitCad)

    assert solidcraft["major"] == mitcad.params["major"] == end
    assert solidcraft["minor_radius"] == mitcad.params["minor_radius"] == 15


def test_both_programs_put_a_side_of_a_polygon_at_the_same_place():
    """Checks that a rotated polygon stands on the same side in both programs, one with
    an angle and the other with a point.

    ---
    given: a hexagon at x=20 that is rotated a quarter.
    expect: the side that was at the bottom is at the right, 6.5 from the center.
    """
    polygon = RegularPolygon(6, across_flats=13).at(x=20).rotate(90)

    assert drawn(polygon, SolidCraft)[1].params["angle"] == pytest.approx(0)
    assert drawn(polygon, MitCad)[0].params["vertex"] == pytest.approx([26.5, 0])


def test_the_program_rounds_the_corners_of_a_rectangle():
    """Checks that SolidCraft gets one round rectangle, and lines with round corners
    when it is rotated, because its command only works along the axes.

    ---
    given: a rectangle with round corners, along the axes and rotated.
    expect: one command in SolidCraft; four lines and then four corners elsewhere.
    """
    rectangle = Rectangle(60, 40, radius=5)
    rotated = Rectangle(60, 40, radius=5).rotate(30)
    lines = ["sketch.line"] * 4 + ["sketch.fillet"] * 4

    solidcraft = [one.name for one in drawn(rectangle, SolidCraft)[1:-1]]
    leaning = [one.name for one in drawn(rotated, SolidCraft)[1:-1]]
    mitcad = [one.name for one in drawn(rectangle, MitCad)]

    assert solidcraft == ["sketch.rectangle.rounded"]
    assert leaning == lines
    assert mitcad == ["sketch.add_line"] * 4 + ["sketch.fillet"] * 4


def test_a_slot_is_given_by_its_centers():
    """Checks that the full length becomes the distance between the round ends.

    ---
    given: a slot of 28 by 8 at y=5.
    expect: centers that are 20 apart, on y=5.
    """
    (slot,) = drawn(Slot(28, 8).at(y=5), MitCad)

    assert (slot.params["a"], slot.params["b"]) == ([-10, 5], [10, 5])
