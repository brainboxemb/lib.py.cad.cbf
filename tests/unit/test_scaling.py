"""A frame follows a scale, and a scaled solid is placed in the right order.

---
architecture: [ARCH-SCALE-01]
"""

import math

import pytest

from cbf import Box, Cylinder, Edges, Plane, this
from cbf.backends.plan import Finished, Scaled, place

BLOCK = Box(60, 40, 20)


def close(one, other):
    return all(
        math.isclose(a, b, abs_tol=1e-9) for a, b in zip(one, other, strict=True)
    )


def test_a_slanted_face_stays_square_to_its_normal():
    """Checks that a sketch on a face lies on that face after a scale that slants it.

    ---
    given: a box turned by 30 degrees, and then made twice as long along X.
    expect: the frame of its right side is that of the slanted face.
    """
    face = BLOCK.copy().rotate(z=30).scale(x=2).right
    x, y, z = (face.frame.direction(axis) for axis in ((1, 0, 0), (0, 1, 0), (0, 0, 1)))
    cos, sin = math.cos(math.pi / 6), 0.5
    length = math.hypot(cos / 2, sin)
    assert close(z, (cos / 2 / length, sin / length, 0))
    assert close(y, (0, 0, 1))
    assert close(face.frame.origin, (2 * 30 * cos, 30 * sin, 0))
    assert not face.frame.is_mirrored
    assert abs(sum(a * b for a, b in zip(x, z, strict=True))) < 1e-9


@pytest.mark.parametrize(
    ("turn", "factors"), [({"z": 90}, (1, 2, 3)), ({"x": 90}, (2, 3, 1))]
)
def test_a_quarter_turn_changes_the_places_of_the_factors(turn, factors):
    """Checks that no move is needed after a quarter turn.

    ---
    given: a box with a factor for each axis, turned by 90 degrees afterwards.
    expect: the factors along the axes of the world, and no turn after the scale.
    """
    part = place(BLOCK.scale(x=2, y=1, z=3).rotate(**turn).node)
    assert isinstance(part, Scaled)
    assert part.how.factors == factors
    assert part.how.turn is None


def test_a_shape_and_its_scaled_copy_are_not_the_same():
    """Checks that an edge is only found on the shape that the author names.

    ---
    given: a pin with a smaller copy of itself cut out, at the same place.
    expect: the top of the pin is that of the shape that is not scaled.
    """
    pin = Cylinder(d=20, h=20)
    part = place((pin - pin.scale(0.5)).fillet(1, Edges.around(pin.top)).node)
    assert isinstance(part, Finished)
    ((face,),) = part.edges[0].pairs
    (shape,) = face.shapes
    assert shape.later == ()


@pytest.mark.parametrize(
    ("change", "thickness"),
    [
        (lambda case: case.scale(3), 6),
        (lambda case: case.scale(z=3), 6),
        (lambda case: case.scale(x=3), 2),
        (lambda case: case.rotate(x=90).scale(y=3).rotate(x=-90), 6),
    ],
)
def test_a_wall_gets_thicker_with_the_scale(change, thickness):
    """Checks that a sketch on the inside of a wall lies on that wall after a scale.

    ---
    given: a hollow box with walls of 2, and scales along and across its bottom.
    expect: the inside of the bottom is as far from the outside as the wall is thick.
    """
    case = change(BLOCK.shell(2, open=this.top))
    outside, inside = case.bottom.frame.origin, case.inside.bottom.frame.origin
    assert math.isclose(math.dist(outside, inside), thickness)


def test_a_side_of_a_split_is_made_once():
    """Checks that moving a side moves the same side when you ask for it again.

    ---
    given: a split of which the positive side is moved.
    expect: the same solid, with its new origin.
    """
    halves = Box(9, 9, 9).split(Plane.XY)
    halves.positive.move(z=5)
    assert halves.positive.origin == (0, 0, 5)
    assert halves.negative.origin == (0, 0, 0)
