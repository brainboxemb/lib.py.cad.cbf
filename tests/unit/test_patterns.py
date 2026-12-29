"""A pattern is planned as one part, and the faces of its copies are found again.

---
architecture: [ARCH-PATTERN-01]
complexity: medium
reason: A list of separate tests, each easy to follow.
"""

import pytest

from cbf import (
    Box,
    Circle,
    Circular,
    Cylinder,
    Edges,
    Linear,
    Plane,
    Rectangular,
    Sketch,
    ir,
)
from cbf.backends.base import Command
from cbf.backends.curves import Curves
from cbf.backends.edges import Made
from cbf.backends.mitcad import names as mitcad
from cbf.backends.plan import Grid, Patterned, Placed, PlacedFace, place
from cbf.backends.plan.layouts import spread
from cbf.backends.solidcraft import names as solidcraft
from cbf.ir.frame import Frame

BOX = Placed(ir.Box(6, 4, 2), Frame())
LINK = {"F1": Made(BOX)}


def test_a_pattern_stays_one_tool_of_a_cut():
    """Checks that the plan does not write out the copies, so that the CAD program can
    use a pattern of its own.

    ---
    given: a box minus a row of three holes, turned a quarter around Z as a whole.
    expect: one tool that is a pattern, of which the steps go along y now.
    """
    row = Cylinder(d=1, h=9).pattern(Linear(3, x=2))

    (tool,) = place((Box(9, 9, 9) - row).rotate(z=90).node).tools

    assert isinstance(tool, Patterned)
    assert tool.layout.ways == (ir.Way(3, (0, 2, 0)),)


def test_a_pattern_on_a_sketch_stays_a_pattern():
    """Checks that the CAD program repeats a 2D shape itself, and that only the first of
    two patterns is written out.

    ---
    given: a pattern of a pattern of a circle, on a sketch.
    expect: a drawing that repeats two circles, two times along y.
    """
    with Sketch(Plane.XY) as section:
        Circle(d=1).pattern(Linear(2, x=5)).pattern(Linear(2, y=7))

    (repeated,) = place(section.extrude(1).node).solid.shapes

    assert [shape.frame.origin for shape in repeated.shapes] == [(0, 0, 0), (5, 0, 0)]
    assert repeated.layout.ways == (ir.Way(2, (0, 7, 0)),)


def test_a_shape_with_a_hole_is_written_out():
    """Checks that a ring on a sketch becomes separate drawings, because its hole is cut
    from the solid.

    ---
    given: a pattern of two rings.
    expect: a join of two cuts, and the second circle and its hole are both at x=5.
    """
    with Sketch(Plane.XY) as section:
        (Circle(d=3) - Circle(d=1)).pattern(Linear(2, x=5))

    whole = place(section.extrude(1).node)
    (second,) = whole.tools
    drawings = [part.solid.shapes for part in (second.base, *second.tools)]

    assert (whole.operation, second.operation) == ("join", "cut")
    assert [shape.frame.origin[0] for (shape,) in drawings] == [5, 5]


@pytest.mark.parametrize(
    ("skip", "pieces"),
    [
        ([(1, 1)], [((0, 0), [(3, 10), (3, 20)], ((1, 1),))]),
        ([(0, 0)], [((0, 40), [(3, 10), (3, -20)], ((0, 2),))]),
        ([(0, 0), (0, 1), (0, 2)], [((10, 0), [(2, 10), (3, 20)], ())]),
        (
            [(0, 0), (0, 2), (2, 0), (2, 2)],
            [
                ((0, 20), [], ()),
                ((10, 0), [(3, 20)], ()),
                ((20, 20), [], ()),
            ],
        ),
    ],
)
def test_a_pattern_begins_at_a_place_that_is_there(skip, pieces):
    """Checks how the plan leaves out places, because a CAD program always keeps the
    first one.

    ---
    given: a grid of 3 along x and 3 along y, with places left out.
    expect: >-
      it begins in another corner when the first one is left out, without a row that is
      empty. Without any corner, every column is on its own.
    """
    layout = Rectangular(3, 3, x=10, y=20, skip=skip).places

    found = [
        (first.origin[:2], [(w.count, sum(w.step)) for w in rest.ways], rest.skip)
        for first, rest in spread(layout, Frame())
    ]

    assert found == pieces


def test_a_copied_curve_keeps_the_name_of_its_segment():
    """Checks that a wall can be found again on every copy, although the CAD program
    gives the copied curves new ids.

    ---
    given: two curves, the second with a name, and four new curves of two copies.
    expect: the second and the fourth new curve have that name.
    """
    curves = Curves()
    curves.add(Command("line", {}, draws=1), ["a"])
    curves.add(Command("line", {}, draws=1, segment="rim"), ["b"])

    curves.add_copies(curves.of((1,)), ["c", "d", "e", "f"])

    assert curves.segments == {"b": "rim", "d": "rim", "f": "rim"}


def test_a_copy_around_an_axis_turns_along():
    """Checks where a copy of a circular pattern is, and which way it points. CBF needs
    this to find the faces of the copy again.

    ---
    given: a shape at x=10 that is repeated four times around Z.
    expect: the second copy is at y=10 and its X axis points along Y.
    """
    pattern = place(Box(1, 2, 3).move(x=10).pattern(Circular(4)).node)

    second = pattern.layout.put(pattern.base.frame, (1,))

    assert second.origin == (0, 10, 0)
    assert second.direction((1, 0, 0)) == (0, 1, 0)


def test_a_chosen_face_of_a_pattern_is_on_every_copy():
    """Checks that one choice of the author stands for the same face on all copies.

    ---
    given: the rims of two holes in a pattern.
    expect: one face with both places.
    """
    holes = Cylinder(d=1, h=9).pattern(Linear(2, x=4))
    solid = (Box(9, 9, 9) - holes).fillet(0.1, Edges.around(holes.side))

    ((face,),) = place(solid.node).edges[0].pairs

    assert [shape.frame.origin for shape in face.shapes] == [(0, 0, 0), (4, 0, 0)]


@pytest.mark.parametrize(
    ("read", "name", "second", "first"),
    [
        (solidcraft, "F1:+z@F4.4|F1:-x@F4.4#[F2:side,F1:-y]", 1, 1),
        (solidcraft, "F1:+z@F4.2|F1:-x@F4.2", 0, 2),
        (mitcad, "E{F4:inst4(F1:top)|F4:inst4(F1:side3)#1}", 1, 1),
        (mitcad, "E{F4:inst2(F1:top)|F4:inst2(F1:side3)}", 0, 2),
    ],
)
def test_a_face_of_a_copy_is_the_face_of_that_place(read, name, second, first):
    """Checks that the number that a program gives to a copy leads to the right place.
    The programs do not count a grid in the same order.

    ---
    given: >-
      an edge of a copied box, in the names of each program, from a grid of 3 along x
      and 3 along y.
    expect: the top and the left side of the box at the place of that copy.
    notes: >-
      SolidCraft counts along y first and MitCAD along x. Copy 2 is therefore at another
      place in each of them, and copy 4 is in the middle for both.
    """
    grid = Grid((ir.Way(3, (10, 0, 0)), ir.Way(3, (0, 20, 0))))
    along = (first, second) if read is mitcad else (second, first)
    there = Placed(BOX.solid, Frame(origin=(along[0] * 10, along[1] * 20, 0)))

    assert read.sides_of(name, LINK | {"F4": grid}, {}) == {
        frozenset({PlacedFace(there, side)}) for side in ("top", "left")
    }


@pytest.mark.parametrize(
    ("read", "name"),
    [
        (solidcraft, "F5:blend(F1:+z|F1:-x)@F4.1|F1:+z@F4.1"),
        (mitcad, "E{F4:inst1(F5:fillet(E{F1:top|F1:side3}))|F4:inst1(F1:top)}"),
    ],
)
def test_a_copied_round_edge_lies_between_the_copied_faces(read, name):
    """Checks that the round edges of a shape are copied too, so that the side of a
    rounded box still includes its corners in a pattern.

    ---
    given: the name of a round edge between the top and the left side, in a copy.
    expect: a made face between the top and the left side of that copy.
    """
    row = Grid((ir.Way(2, (10, 0, 0)),))
    there = Placed(BOX.solid, Frame(origin=(10, 0, 0)))
    sides = read.sides_of(name, LINK | {"F4": row}, {})
    faces = {face for side in sides for face in side}

    (made,) = (face for face in faces if not isinstance(face, PlacedFace))

    assert made.between == {
        frozenset({PlacedFace(there, side)}) for side in ("top", "left")
    }
