"""An extrude through everything becomes a cut, and a pattern of that cut.

---
api: [API-EXTRUDE]
architecture: [ARCH-THROUGH-01]
rules: [THROUGH-01, THROUGH-02, THROUGH-03]
"""

import pytest

from cbf import (
    Axis,
    Box,
    Circular,
    InvalidModelError,
    Linear,
    Plane,
    Rectangle,
    Rectangular,
    Sketch,
)
from cbf.backends import MitCad, SolidCraft
from cbf.backends.plan import Opened, Patterned, Placed


def opening(plane):
    """Return a square of 4 that goes through everything from a plane or a face."""
    with Sketch(plane) as sketch:
        Rectangle(4, 4)
    return sketch.extrude(through_all=True)


def test_the_program_repeats_a_cut_on_the_plane_of_the_sketch():
    """Checks that a grid stays a pattern, also when the plan has to split it in rows.

    ---
    given: a grid of 3 by 3 without its corners, and one more opening.
    expect: >-
      the middle row as a pattern and the two single places as cuts, and the other one.
    """
    plate = Box(60, 40, 10)
    corners = [(0, 0), (0, 2), (2, 0), (2, 2)]
    grid = opening(plate.top).pattern(Rectangular(3, 3, x=10, y=10, skip=corners))

    part = SolidCraft().plan((plate - grid - opening(plate.top).move(x=-10)).node)

    assert isinstance(part, Opened)
    kinds = [type(one) for one in part.openings]
    assert kinds == [Placed, Patterned, Placed, Placed]


def test_every_place_is_a_cut_when_the_program_cannot_repeat_it():
    """Checks the patterns that a program would make too short, or not completely.

    ---
    given: copies that leave the plane of the sketch, and a pattern of a pattern.
    expect: a cut for every place.
    """
    plate = Box(60, 40, 10)
    row = opening(plate.top).pattern(Linear(2, x=10))
    turned = opening(plate.top).pattern(Circular(4, axis=Axis.X))
    risen = opening(plate.top).pattern(Linear(4, x=5, z=-2))

    for tool in (row.pattern(Linear(2, y=10)), turned, risen):
        part = SolidCraft().plan((plate - tool).node)
        assert [type(one) for one in part.openings] == [Placed] * 4


def test_the_pieces_are_joined_before_the_next_cut():
    """Checks that no cut works on a name that lost a piece, and that the last cut
    leaves the pieces alone.

    ---
    given: an opening, and then one with a pattern.
    expect: one body after both cuts, and not after the pattern.
    """
    plate = Box(60, 40, 10)
    row = opening(plate.top).pattern(Linear(3, x=10))
    model = plate - opening(plate.top).move(x=-10) - row

    for backend in (SolidCraft(), MitCad()):
        commands = backend.translate(model.node)
        cuts = [one for one in commands if _cuts(one) or one.changes]
        assert [one.one_body for one in cuts] == [True, True, False]


def test_a_mirror_image_goes_into_the_material_too():
    """Checks the direction where x and y of the sketch make a plane that looks the
    other way. MitCAD draws on the plane itself, so there it stays the same.

    ---
    given: a plate with an opening, and its image about YZ.
    expect: the plate is cut down; in the image it is the other direction.
    """
    plate = Box(60, 40, 10)
    cut = (plate - opening(plate.top)).move()
    image = plate - opening(plate.top).mirror(Plane.YZ)

    assert _last(cut, SolidCraft)["direction"] == "negative"
    assert _last(image, SolidCraft)["direction"] == "positive"
    assert _last(cut, MitCad)["def"]["flip"] is True
    assert _last(image, MitCad)["def"]["flip"] is True


def test_an_opening_is_no_model():
    """Checks that it is refused before a CAD program starts, also when it was repeated.

    ---
    given: a model that is only an opening.
    expect: an error that says what to do.
    """
    model = opening(Plane.XY).pattern(Linear(2, x=10))

    with pytest.raises(InvalidModelError, match="Cut it from a solid"):
        SolidCraft().translate(model.node)


def _cuts(command):
    params = command.params
    return "cut" in (params.get("operation"), params.get("def", {}).get("operation"))


def _last(solid, backend):
    """Return the last command that a backend sends for a solid."""
    return backend().translate(solid.node)[-1].params
