"""An outline becomes segments, and those become commands.

---
api: [API-OUTLINE, API-OUTLINE-CLOSE]
architecture: [ARCH-SKETCH-01]
rules: [OUTLINE-01, OUTLINE-02]
"""

import pytest

from cbf import NotSupportedError, Outline, Plane, Sketch, ir
from cbf.backends import MitCad, SolidCraft


def drawn(outline):
    """Extrude an outline that was drawn outside a block."""
    with Sketch(Plane.XY) as sketch:
        outline.copy()
    return sketch.extrude(5).node


def test_close_draws_a_line_only_when_the_outline_is_not_back_yet():
    """Checks that an author may draw the last line or leave it to close.

    ---
    given: >-
      a triangle of which the last line is drawn, in steps of 0.1 and 0.2 that do not
      come back at exactly 0, and the same triangle without its last line.
    expect: twice the same three segments, ending at exactly (0, 0).
    notes: >-
      In Python 0.1 + 0.2 - 0.3 is 6e-17 and not 0. A line that short would make the CAD
      program refuse the sketch.
    """
    steps = Outline(0, 0).right(0.1).right(0.2).up(1)

    whole = Outline(0, 0).right(0.1).right(0.2).up(1).line_by(-0.3, -1).close()

    assert whole.node == steps.close().node
    assert whole.node.segments[-1] == ir.Segment((0, 0))


def test_mitcad_draws_between_points_that_are_there_already():
    """Checks that the segments share their points. MitCAD does not join two curves that
    only happen to end at the same place.

    ---
    given: an outline of a line, an arc with a name and a line, with one round corner.
    expect: >-
      a sketch with three points; every segment runs from the last point to the next
      one, the arc has its name, and the corner is chosen with its point.
    probes: [PROBE-OUTLINE-02]
    """
    outline = Outline(0, 0).right(9, radius=1).arc_to(0, 9, through=(6, 6), name="arc")

    sketch, *curves, _ = MitCad().translate(drawn(outline.close()))

    points = sketch.params["def"]["entities"]
    assert [point["at"] for point in points] == [[9, 0], [0, 9], [0, 0]]
    ends = [
        (curve.params["start"], curve.params["end"], curve.segment)
        for curve in curves[:3]
    ]
    assert ends == [("p3", "p1", None), ("p1", "p2", "arc"), ("p2", "p3", None)]
    assert curves[3].params == {"sketch": "F1", "points": ["p1"], "radius": 1}


def test_solidcraft_refuses_one_round_corner_between_two_segments():
    """Checks that CBF does not let SolidCraft choose which corner becomes round.

    ---
    given: half a disc with one round corner.
    expect: an error that says how to draw it.
    notes: >-
      SolidCraft finds a corner by the two curves beside it. Here the same two curves
      meet at both corners.
    probes: [PROBE-OUTLINE-01]
    """
    half = Outline(-9, 0).arc_to(9, 0, through=(0, 9), radius=2).close()

    with pytest.raises(NotSupportedError, match="Draw one of them in two parts"):
        SolidCraft().translate(drawn(half))
