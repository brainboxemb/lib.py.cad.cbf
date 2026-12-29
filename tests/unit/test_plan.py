"""The planner gives every basic shape its final position.

---
architecture: [ARCH-PLAN-01, ARCH-CUT-01, ARCH-COMBINE-01, ARCH-EDGE-01]
complexity: medium
reason: A list of separate tests, each easy to follow.
"""

import pytest

from cbf import (
    Box,
    Circle,
    Cylinder,
    Edges,
    InvalidModelError,
    Plane,
    Rectangle,
    Sketch,
    ir,
)
from cbf.backends.plan import ChosenFace, Combined, Placed, place
from cbf.ir.frame import Frame


def test_moves_add_up():
    """Checks that moves after each other are calculated together, so that the CAD
    program gets the shape at its final place.

    ---
    given: a box that is moved twice, by x=5 and by x=1, z=2.
    expect: one position, (6, 0, 2), and no separate moves.
    """
    assert place(Box(1, 2, 3).move(x=5).move(x=1, z=2).node) == Placed(
        ir.Box(1, 2, 3), Frame(origin=(6, 0, 2))
    )


def test_a_quarter_turn_gives_exact_numbers():
    """Checks that a turn of 90 degrees leaves no rounding noise in the position and the
    direction of a shape.

    ---
    given: a cylinder that is turned 90 degrees around X and then moved to x=15.
    expect: >-
      its axis points exactly to -Y, without rounding errors, and it stands at x=15.
    notes: >-
      In Python the cosine of 90 degrees is 6e-17 and not 0. That noise would go into
      the commands, and two shapes at the same place would no longer be equal.
    """
    placed = place(Cylinder(d=8, h=20).rotate(x=90).move(x=15).node)

    assert placed.frame.direction((0, 0, 1)) == (0, -1, 0)
    assert placed.frame.origin == (15, 0, 0)


def test_rotation_order_is_x_then_y_then_z():
    """Checks the order in which one rotation goes around the three axes. Another order
    gives another result.

    ---
    given: one rotation around both X and Z.
    expect: X goes first, so the Z axis of the box ends at +X.
    """
    frame = place(Box(1, 1, 1).rotate(x=90, z=90).node).frame

    # Z turns to -Y around X, and -Y turns to +X around Z.
    assert frame.direction((0, 0, 1)) == (1, 0, 0)


def test_moving_a_cut_moves_both_parts():
    """Checks that a move of a combined solid reaches every shape in it, because no
    separate move is left in the plan.

    ---
    given: a cut that is moved as a whole by z=5.
    expect: the box and its tool both move by z=5, and the tool keeps its own x=2.
    """
    placed = place((Box(9, 9, 9) - Box(1, 1, 1).move(x=2)).move(z=5).node)

    assert placed == Combined(
        "cut",
        Placed(ir.Box(9, 9, 9), Frame(origin=(0, 0, 5))),
        (Placed(ir.Box(1, 1, 1), Frame(origin=(2, 0, 5))),),
    )


def test_a_moved_shape_turns_in_place_but_its_tool_swings_around():
    """Checks that a combined solid turns as a whole around the origin of its first
    shape, so that a hole stays at the same place in the plate.

    ---
    given: a quarter turn around Z of a box at x=10 with a tool at x=12.
    expect: the box stays at (10, 0, 0) and the tool goes to (10, 2, 0).
    """
    shape = Box(9, 9, 9).move(x=10) - Box(1, 1, 1).move(x=12)
    placed = place(shape.rotate(z=90).node)

    assert placed.base.frame.origin == (10, 0, 0)
    assert placed.tools[0].frame.origin == (10, 2, 0)


def test_cuts_after_each_other_become_one_cut():
    """Checks that the planner puts all cuts of one solid together, so that no cut
    follows one that split the solid.

    ---
    given: two cuts after each other, a - b - c.
    expect: one cut with two tools, in the order they were written.
    """
    placed = place((Box(9, 9, 9) - Box(1, 1, 1) - Box(2, 2, 2)).node)

    assert [tool.solid.length for tool in placed.tools] == [1, 2]


def sizes(parts):
    return [part.solid.length for part in parts]


def test_joined_tools_are_cut_directly():
    """Checks that shapes that are joined only to cut with them are not joined first,
    because the CAD program takes them all in one cut.

    ---
    given: a box minus two joined boxes, a - (b + c).
    expect: one cut with two tools, and no join.
    """
    placed = place((Box(9, 9, 9) - (Box(1, 1, 1) + Box(2, 2, 2))).node)

    assert (placed.operation, sizes(placed.tools)) == ("cut", [1, 2])


def test_joins_become_one_join_wherever_the_brackets_are():
    """Checks that brackets that make no difference for the solid make no difference for
    the commands either.

    ---
    given: (a + b) + c and a + (b + c).
    expect: for both one join of a with the tools b and c.
    """
    a, b, c = Box(1, 1, 1), Box(2, 2, 2), Box(3, 3, 3)

    placed = place((a + b + c).node)

    assert (placed.operation, sizes(placed.tools)) == ("join", [2, 3])
    assert place((a + (b + c)).node) == placed


def test_intersections_stay_separate():
    """Checks that intersections are not put together in one command, as cuts and joins
    are.

    ---
    given: a & b & c.
    expect: >-
      an intersection of a and b, and then one with c; several tools at once would mean
      b or c.
    """
    placed = place((Box(9, 9, 9) & Box(1, 1, 1) & Box(2, 2, 2)).node)

    assert (placed.operation, sizes(placed.tools)) == ("intersect", [2])
    assert (placed.base.operation, sizes(placed.base.tools)) == ("intersect", [1])


def test_a_cut_after_a_join_works_on_the_whole_join():
    """Checks that a cut after a join also cuts the shape that was added, and not only
    the first one.

    ---
    given: a + b - c.
    expect: a cut with tool c, and the join of a and b as its base.
    """
    placed = place((Box(9, 9, 9) + Box(1, 1, 1) - Box(2, 2, 2)).node)

    assert (placed.operation, sizes(placed.tools)) == ("cut", [2])
    assert placed.base.operation == "join"


def test_a_chosen_face_belongs_to_the_shape_at_its_final_place():
    """Checks that a face that the author chose is still found after the whole solid was
    moved.

    ---
    given: a hole at x=2 whose rim is rounded, moved as a whole by x=5.
    expect: the chosen face is that of the cylinder at x=7.
    """
    hole = Cylinder(d=1, h=9).move(x=2)
    solid = (Box(9, 9, 9) - hole).fillet(1, Edges.around(hole.side)).move(x=5)

    ((face,),) = place(solid.node).edges[0].pairs

    assert face == ChosenFace(
        (Placed(ir.Cylinder(1, 9), Frame(origin=(7, 0, 0))),), "side"
    )


def test_a_shape_at_two_places_is_refused():
    """Checks that CBF does not choose by itself when the face that the author names is
    at two places in the solid.

    ---
    given: the hole of a part that is used at two places.
    expect: an error with the line and the choice, instead of a guess.
    """
    hole = Cylinder(d=1, h=9)
    part = Box(9, 9, 9) - hole
    solid = (part + part.copy().move(x=20)).fillet(1, Edges.around(hole.side))

    with pytest.raises(
        InvalidModelError, match=r"test_plan.py:\d+: Edges.around.* 2 places"
    ):
        place(solid.node)


def test_a_drawing_with_holes_becomes_two_drawings():
    """Checks how a sketch with holes and separate shapes is split into drawings that a
    CAD program can make.

    ---
    given: a rectangle with two holes and a separate circle, extruded.
    expect: >-
      the holes together in one drawing that is cut from the rectangle, and every
      drawing belongs to the same extrude, whose faces the author can name.
    """
    with Sketch(Plane.XY) as sketch:
        Rectangle(60, 40) - Circle(d=8) - Circle(d=6).at(x=15)
        Circle(d=4).at(x=50)

    joined = place(sketch.extrude(5).node)

    cut, (apart,) = joined.base, joined.tools
    drawings = [cut.base, *cut.tools, apart]
    assert (joined.operation, cut.operation) == ("join", "cut")
    assert [len(drawing.solid.shapes) for drawing in drawings] == [1, 2, 1]
    assert len({drawing.named for drawing in drawings}) == 1
