"""A pattern is planned as one part, and the faces of its copies are found again.

---
architecture: [ARCH-PATTERN-01]
complexity: medium
reason: A list of separate tests, each easy to follow.
"""

import pytest

from cbf import Box, Circle, Circular, Cylinder, Edges, Linear, Plane, Sketch, ir
from cbf.backends.edges import Made
from cbf.backends.mitcad import names as mitcad
from cbf.backends.plan import Grid, Patterned, Placed, PlacedFace, place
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


def test_a_pattern_on_a_sketch_becomes_drawings():
    """Checks that every copy of a 2D shape is drawn, because the CAD program does not
    make a pattern on a sketch.

    ---
    given: a pattern of a pattern of a circle, on a sketch.
    expect: one drawing with four circles, each at its own place.
    """
    with Sketch(Plane.XY) as section:
        Circle(d=1).pattern(Linear(2, x=5)).pattern(Linear(2, y=7))

    drawing = place(section.extrude(1).node).solid

    assert [shape.frame.origin[:2] for shape in drawing.shapes] == [
        (0, 0),
        (5, 0),
        (0, 7),
        (5, 7),
    ]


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
