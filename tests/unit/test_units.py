"""The numbers of a model become millimeters, once and for every kind of length.

---
rules: [UNITS-01]
architecture: [ARCH-UNITS-01]
"""

from dataclasses import fields
from typing import get_args

import pytest

from cbf import ir
from cbf.backends.units import scale
from cbf.ir import Frame

NODES = [
    value
    for value in vars(ir).values()
    if isinstance(value, type) and hasattr(value, "__dataclass_fields__")
]


def test_every_length_changes_and_nothing_else():
    """Checks the kinds of lengths that a tree can hold: a size, a point, an offset and
    the origin of a frame. Angles, directions and names must stay the same.

    ---
    given: a tree with a turned, moved and drawn part and a fillet, 10 times as large.
    expect: every length is 10 times as large, and the rest is the same.
    """

    def tree(one):
        line = ir.Segment((one, 0), radius=one / 10, name="rim")
        arc = ir.Segment((0, one), through=(one, one))
        turned = Frame(((0, -1, 0), (1, 0, 0), (0, 0, 1)), (one, 2 * one, 0))
        drawn = ir.Place(ir.Extrude(ir.Outline((line, arc)), 3 * one), turned)
        box = ir.Rotate(ir.Box(one, one, one), (0, 0, 45), (one, 0, 0))
        edges = ir.Edges(((ir.Face(box, "top"), None),))
        return ir.Join(ir.Fillet(box, one / 4, (edges,)), ir.Move(drawn, (0, 0, one)))

    assert scale(tree(4.0), 10) == tree(40.0)


@pytest.mark.parametrize("node", NODES, ids=lambda node: node.__name__)
def test_every_number_in_the_tree_has_a_kind(node):
    """Checks that nobody adds a bare number to the tree. The type of a field decides
    whether it is a length, so a bare number would silently keep its old size.

    ---
    given: the fields of every kind of node.
    expect: a Length, a Point, a Vector or an Angle, and never only float.
    """
    for field in fields(node):
        assert float not in (get_args(field.type) or (field.type,)), field.name
