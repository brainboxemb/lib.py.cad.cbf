"""A mirror image is planned together with its shape, and drawn on the right way up.

---
architecture: [ARCH-MIRROR-01]
"""

from cbf import Axis, Box, Circle, Circular, Cylinder, Plane, Rectangle, Sketch
from cbf.backends.plan import Combined, Drawing, Mirrored, Patterned, Repeated, place
from cbf.ir import Frame


def test_a_shape_and_its_image_are_one_part():
    """Checks that the plan sees that the first shape is there already.

    ---
    given: a plate minus a hole, minus a pin, minus the image of the hole.
    expect: a cut with the pin, and before it a cut with the hole and its image.
    """
    hole, pin = Cylinder(d=2, h=9).at(x=5), Cylinder(d=1, h=9)

    plan = place((Box(20, 9, 2) - hole - pin - hole.mirror(Plane.YZ)).node)

    assert isinstance(plan, Combined)
    cuts = [type(one.tools[0]).__name__ for one in (plan.base, plan)]
    assert cuts == ["Patterned", "Placed"]


def test_an_image_alone_stays_apart():
    """Checks that a hole at another place does not count as the first shape.

    ---
    given: a plate minus a hole, minus the image of another hole.
    expect: the image is a part of its own.
    """
    hole = Cylinder(d=2, h=9).at(x=5)

    plan = place((Box(20, 9, 2) - hole - hole.copy().move(y=1).mirror(Plane.YZ)).node)

    assert isinstance(plan.tools[1], Mirrored)


def test_the_image_of_a_pattern_goes_around_the_other_way():
    """Checks that a sketch gets a real position and an angle that a program can use.

    ---
    given: a bar three times over 90 degrees, with its image about y.
    expect: two patterns, one over 90 and one over -90 degrees.
    """
    with Sketch(Plane.XY) as section:
        bar = Rectangle(6, 2).at(x=20)
        bar.pattern(Circular(3, angle=90)).mirror(Axis.Y)

    drawing = place(section.extrude(5).node).solid

    assert isinstance(drawing, Drawing)
    assert [one.layout.turn.angle for one in drawing.shapes] == [90, -90]
    assert not any(one.layout.axis.is_mirrored for one in drawing.shapes)


def test_a_moved_drawing_keeps_no_mirror_line():
    """Checks that a program only mirrors about an axis of the sketch itself.

    ---
    given: a circle and its image, moved together along x.
    expect: two circles that are drawn at their place, and no mirror.
    """
    with Sketch(Plane.XY) as section:
        hole = Circle(d=4).at(x=5)
        (hole + hole.mirror(Axis.Y)).at(x=20)

    shapes = place(section.extrude(5).node).solid.shapes

    assert not any(isinstance(one, Repeated | Patterned) for one in shapes)
    assert sorted(one.frame.origin[0] for one in shapes) == [10, 20]


def test_an_image_of_an_image_is_the_shape():
    """Checks the arithmetic of a mirror on a slanted plane.

    ---
    given: a frame that is mirrored twice about the same slanted plane.
    expect: the same frame, and in between it is no real position.
    """
    plane = Frame().rotated((20, 30, 40), (0, 0, 0)).moved((1, 2, 3))

    once = Frame().mirrored(plane)

    assert once.is_mirrored
    twice = once.mirrored(plane)
    assert [round(n, 9) for row in twice.rotation for n in row] == [
        *(1, 0, 0),
        *(0, 1, 0),
        *(0, 0, 1),
    ]
