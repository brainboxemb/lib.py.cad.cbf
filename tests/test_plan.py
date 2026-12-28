"""The planner gives every basic shape its final position."""

from dataclasses import dataclass

import pytest

from cbf import Box, Cylinder, NotSupportedError, ir
from cbf.backends import BACKENDS
from cbf.backends.frame import Frame
from cbf.backends.plan import Placed, PlacedCut, place


def test_moves_add_up():
    assert place(Box(1, 2, 3).move(x=5).move(x=1, z=2).node) == Placed(
        ir.Box(1, 2, 3), Frame(origin=(6, 0, 2))
    )


def test_a_quarter_turn_gives_exact_numbers():
    placed = place(Cylinder(d=8, h=20).rotate(x=90).move(x=15).node)

    assert placed.frame.direction((0, 0, 1)) == (0, -1, 0)
    assert placed.frame.origin == (15, 0, 0)


def test_rotation_order_is_x_then_y_then_z():
    frame = place(Box(1, 1, 1).rotate(x=90, z=90).node).frame

    # Z turns to -Y around X, and -Y turns to +X around Z.
    assert frame.direction((0, 0, 1)) == (1, 0, 0)


def test_moving_a_cut_moves_both_parts():
    placed = place((Box(9, 9, 9) - Box(1, 1, 1).move(x=2)).move(z=5).node)

    assert placed == PlacedCut(
        Placed(ir.Box(9, 9, 9), Frame(origin=(0, 0, 5))),
        (Placed(ir.Box(1, 1, 1), Frame(origin=(2, 0, 5))),),
    )


def test_a_moved_shape_turns_in_place_but_its_tool_swings_around():
    shape = Box(9, 9, 9).move(x=10) - Box(1, 1, 1).move(x=12)
    placed = place(shape.rotate(z=90).node)

    assert placed.base.frame.origin == (10, 0, 0)
    assert placed.tools[0].frame.origin == (10, 2, 0)


def test_cuts_after_each_other_become_one_cut():
    placed = place((Box(9, 9, 9) - Box(1, 1, 1) - Box(2, 2, 2)).node)

    assert [tool.solid.length for tool in placed.tools] == [1, 2]


@pytest.mark.parametrize("backend", BACKENDS.values())
def test_unknown_node_is_refused_before_anything_is_built(backend):
    @dataclass(frozen=True)
    class Unknown(ir.Node):
        pass

    with pytest.raises(NotSupportedError, match="Unknown"):
        backend().translate(ir.Cut(ir.Box(1, 1, 1), Unknown()))
