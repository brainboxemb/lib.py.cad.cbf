"""What a model author writes becomes the expected tree.

---
api:
  - API-BOX
  - API-CYLINDER
  - API-CUT
  - API-JOIN
  - API-INTERSECT
  - API-AT
  - API-ROTATE
  - API-ANCHOR
  - API-FILLET
architecture: [ARCH-IR-01, ARCH-ORIGIN-01]
complexity: medium
reason: A list of separate tests, each easy to follow.
"""

import operator

import pytest

from cbf import Anchor, Axis, Box, Cylinder, Edges, InvalidModelError, Sphere, ir


def test_cut_holds_both_shapes():
    """Test: a box minus a cylinder.
    Expect: a cut with both shapes, and the box and the cylinder themselves do not
    change.
    """
    box = Box(60, 40, 10)
    cylinder = Cylinder(d=8, h=20)

    result = box - cylinder

    assert result.node == ir.Cut(ir.Box(60, 40, 10), ir.Cylinder(8, 20))
    assert box.node == ir.Box(60, 40, 10)
    assert cylinder.node == ir.Cylinder(8, 20)


@pytest.mark.parametrize(
    ("operation", "node"), [(operator.add, ir.Join), (operator.and_, ir.Intersect)]
)
def test_join_and_intersect_keep_the_order_and_the_first_origin(operation, node):
    """Test: a box at x=5 joined and intersected with a sphere.
    Expect: a node with the box first, and the origin of the box.
    """
    box = Box(9, 9, 9).move(x=5)
    sphere = Sphere(d=8)

    result = operation(box, sphere)

    assert result.node == node(box.node, sphere.node)
    assert result.origin == (5, 0, 0)


def test_radius_becomes_diameter():
    """Test: a cylinder with r=4 and one with d=8.
    Expect: the same tree for both.
    """
    assert Cylinder(r=4, h=20).node == Cylinder(d=8, h=20).node


def test_axis_is_a_quarter_turn():
    """Test: a cylinder along X.
    Expect: a normal cylinder that is turned 90 degrees around Y.
    """
    assert Cylinder(d=8, h=20, axis=Axis.X).node == ir.Rotate(
        ir.Cylinder(8, 20), (0, 90, 0), (0, 0, 0)
    )


def test_at_needs_numbers():
    """Test: a position given as the text "5".
    Expect: an error that names position x.
    """
    with pytest.raises(InvalidModelError, match="position x"):
        Box(1, 2, 3).at(x="5")


def test_rotation_goes_around_the_moved_origin():
    """Test: a box that is moved to (5, 2, 0) and then turned.
    Expect: it turns around (5, 2, 0), not around (0, 0, 0).
    """
    node = Box(1, 2, 3).move(x=5).move(y=2).rotate(z=90).node

    assert isinstance(node, ir.Rotate)
    assert node.pivot == (5, 2, 0)


def test_cut_keeps_the_origin_of_the_first_shape():
    """Test: a box at x=5 minus a box at y=7.
    Expect: the result has its origin at (5, 0, 0).
    """
    shape = Box(9, 9, 9).move(x=5) - Box(1, 1, 1).move(y=7)

    assert shape.origin == (5, 0, 0)


@pytest.mark.parametrize("value", [0, -1, float("nan"), float("inf"), "10", True])
def test_size_must_be_a_positive_number(value):
    """Test: a width that is zero, negative, not finite, a text or a boolean.
    Expect: an error that names the width.
    """
    with pytest.raises(InvalidModelError, match="width"):
        Box(10, value, 10)


@pytest.mark.parametrize("sizes", [{}, {"d": 8, "r": 4}])
def test_cylinder_needs_one_of_diameter_and_radius(sizes):
    """Test: a cylinder without d and r, and one with both.
    Expect: an error that asks for either d or r.
    """
    with pytest.raises(InvalidModelError, match="either d or r"):
        Cylinder(h=10, **sizes)


@pytest.mark.parametrize("operation", [operator.sub, operator.add, operator.and_])
def test_combining_with_something_else_is_a_type_error(operation):
    """Test: a box minus, plus and & the number 5.
    Expect: a TypeError, as Python gives for other types that do not fit.
    """
    with pytest.raises(TypeError):
        operation(Box(1, 1, 1), 5)


@pytest.mark.parametrize("anchor", Anchor)
def test_the_name_of_an_anchor_says_where_it_is(anchor):
    """Test: the 27 anchors, by name and by value.
    Expect: LEFT, FRONT and BOTTOM give -1 and RIGHT, BACK and TOP give 1, for X, Y
    and Z; a side that is not named gives 0.
    """
    words = anchor.name.split("_")
    sides = (("LEFT", "RIGHT"), ("FRONT", "BACK"), ("BOTTOM", "TOP"))

    assert anchor.value == tuple(
        (high in words) - (low in words) for low, high in sides
    )


def test_the_default_anchor_adds_no_move():
    """Test: a box without an anchor, and one with its bottom at the origin.
    Expect: only the box, and the same box moved up by half its height.
    """
    box = ir.Box(60, 40, 10)

    assert Box(60, 40, 10).node == box
    assert Box(60, 40, 10, anchor=Anchor.BOTTOM).node == ir.Move(box, (0, 0, 5))


@pytest.mark.parametrize("name", ["axis", "anchor"])
def test_an_axis_or_anchor_as_text_is_refused(name):
    """Test: a cylinder with a text for its axis or its anchor.
    Expect: an error that names the argument and shows what to write.
    """
    with pytest.raises(InvalidModelError, match=f"{name} must be an {name.title()}"):
        Cylinder(d=8, h=20, **{name: "bottom"})


def test_a_moved_box_keeps_its_faces():
    """Test: the top of a box that is moved, rotated and rounded.
    Expect: each time a face of the shape as it is then.
    """
    box = Box(6, 4, 2)
    moved = box.move(x=5)
    rounded = moved.rotate(z=90).fillet(1, Edges.around(moved.rotate(z=90).top))

    assert box.top.node == ir.Face(ir.Box(6, 4, 2), "top")
    assert moved.top.node == ir.Face(moved.node, "top")
    assert rounded.top.node == ir.Face(rounded.node, "top")
