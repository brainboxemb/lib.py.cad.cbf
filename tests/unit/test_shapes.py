"""What a model author writes becomes the expected tree.

---
api: [API-BOX, API-CYLINDER, API-CUT, API-AT, API-ROTATE]
architecture: [ARCH-IR-01]
"""

import pytest

from cbf import Axis, Box, Cylinder, InvalidModelError, ir


def test_cut_holds_both_shapes():
    box = Box(60, 40, 10)
    cylinder = Cylinder(d=8, h=20)

    result = box - cylinder

    assert result.node == ir.Cut(ir.Box(60, 40, 10), ir.Cylinder(8, 20))
    assert box.node == ir.Box(60, 40, 10)
    assert cylinder.node == ir.Cylinder(8, 20)


def test_radius_becomes_diameter():
    assert Cylinder(r=4, h=20).node == Cylinder(d=8, h=20).node


def test_axis_is_a_quarter_turn():
    assert Cylinder(d=8, h=20, axis=Axis.X).node == ir.Rotate(
        ir.Cylinder(8, 20), (0, 90, 0), (0, 0, 0)
    )


def test_at_needs_numbers():
    with pytest.raises(InvalidModelError, match="position x"):
        Box(1, 2, 3).at(x="5")


def test_rotation_goes_around_the_moved_origin():
    node = Box(1, 2, 3).move(x=5).move(y=2).rotate(z=90).node

    assert isinstance(node, ir.Rotate)
    assert node.pivot == (5, 2, 0)


def test_cut_keeps_the_origin_of_the_first_shape():
    shape = Box(9, 9, 9).move(x=5) - Box(1, 1, 1).move(y=7)

    assert shape.origin == (5, 0, 0)


@pytest.mark.parametrize("value", [0, -1, float("nan"), float("inf"), "10", True])
def test_size_must_be_a_positive_number(value):
    with pytest.raises(InvalidModelError, match="width"):
        Box(10, value, 10)


@pytest.mark.parametrize("sizes", [{}, {"d": 8, "r": 4}])
def test_cylinder_needs_one_of_diameter_and_radius(sizes):
    with pytest.raises(InvalidModelError, match="either d or r"):
        Cylinder(h=10, **sizes)


def test_cutting_something_else_is_a_type_error():
    with pytest.raises(TypeError):
        Box(1, 1, 1) - 5
