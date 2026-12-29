"""An extrude through everything becomes a cut for every place.

---
api: [API-EXTRUDE]
architecture: [ARCH-THROUGH-01]
rules: [THROUGH-01, THROUGH-02, THROUGH-03]
"""

import pytest

from cbf import Box, InvalidModelError, Linear, Plane, Rectangle, Rectangular, Sketch
from cbf.backends import MitCad, SolidCraft
from cbf.backends.plan import Opened


def opening(plane):
    """Return a square of 4 that goes through everything from a plane or a face."""
    with Sketch(plane) as sketch:
        Rectangle(4, 4)
    return sketch.extrude(through_all=True)


def test_every_copy_is_a_cut_of_its_own():
    """Checks that a grid, which the plan splits in rows, still gives every place.

    ---
    given: a grid of 3 by 2, and one more opening.
    expect: seven openings in one part of the plan.
    """
    plate = Box(60, 40, 10)
    grid = opening(plate.top).pattern(Rectangular(3, 2, x=10, y=10))

    part = SolidCraft().plan((plate - grid - opening(plate.top).move(x=-10)).node)

    assert isinstance(part, Opened)
    assert len(part.openings) == 7


def test_the_pieces_are_joined_before_the_next_cut():
    """Checks that no cut works on a name that lost a piece, and that the last cut
    leaves the pieces alone.

    ---
    given: three openings in a plate.
    expect: one body after the first two cuts, and not after the last.
    """
    plate = Box(60, 40, 10)
    model = plate - opening(plate.top).pattern(Linear(3, x=10))

    for backend in (SolidCraft(), MitCad()):
        cuts = [one for one in backend.translate(model.node) if _cuts(one)]
        assert [one.one_body for one in cuts] == [True, True, False]


def test_a_mirror_image_goes_into_the_material_too():
    """Checks the direction where x and y of the sketch make a plane that looks the
    other way.

    ---
    given: a plate with an opening, and its image about XY.
    expect: the plate is cut down; in the image it is the other direction.
    """
    plate = Box(60, 40, 10)
    cut = (plate - opening(plate.top)).move()
    image = plate - opening(plate.top).mirror(Plane.YZ)

    assert _last(cut, SolidCraft)["direction"] == "negative"
    assert _last(image, SolidCraft)["direction"] == "positive"
    assert _last(cut, MitCad)["def"]["flip"] is True
    assert _last(image, MitCad)["def"]["flip"] is False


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
