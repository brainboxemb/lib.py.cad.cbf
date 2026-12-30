"""Change the sizes of a rectangle with round corners in SolidCraft.

---
id: PROBE-SKETCH-05
question: Does a round corner stay right when its radius or the size beside it changes?
program: solidcraft
version: 0.77.0
conclusion: >-
  sketch.rectangle.rounded does, when both corners are fixed. A corner is only fixed
  when one of its coordinates is a formula. A formula with the origin of the sketch does
  that too, and always gives the same number. For loose lines, their ends must be fixed
  before sketch.fillet makes the corners round. Afterwards the end of a line is where
  the arc begins, and that has to move along.
---
"""

import math

import solidcraft

ROWS = ((80, 10), (80, 5), (120, 15), (80, 10))
"""The length and the radius, one after the other. The width is 40."""


def _right(length, radius):
    return round((length * 40 - (4 - math.pi) * radius**2) * 10, 2)


EXPECTED = {
    "corners as numbers": "not right",
    "corners from the origin": [_right(*row) for row in ROWS],
    "lines, fixed after the fillet": "not right",
    "lines, fixed before the fillet": [_right(80, radius) for _, radius in ROWS],
}


def observe():
    loose = _volumes(lambda sketch: _rounded(sketch, [0, -20]))
    fixed = _volumes(lambda sketch: _lines(sketch, is_first=True))
    late = _volumes(lambda sketch: _lines(sketch, is_first=False))
    lines = EXPECTED["lines, fixed before the fillet"]
    right = EXPECTED["corners from the origin"]
    return {
        "corners as numbers": "right" if loose == right else "not right",
        "corners from the origin": _volumes(
            lambda sketch: _rounded(sketch, ["origin.x + (0 mm)", -20])
        ),
        "lines, fixed after the fillet": "right" if late == lines else "not right",
        "lines, fixed before the fillet": fixed,
    }


def _volumes(draw):
    """Draw with a radius of 10, and measure with every row of sizes."""
    with solidcraft.headless() as design:
        cmd = design.cmd
        for name, size in zip(("length", "r"), ROWS[0], strict=True):
            cmd.parameters.add(name=name, expression=f"{size} mm", unit="mm")
        plane = {"origin": [0, 0, 0], "x_dir": [1, 0, 0], "y_dir": [0, 1, 0]}
        cmd.sketch.create(plane=plane)
        draw(cmd.sketch)
        cmd.sketch.finish()
        cmd.solid.extrude(distance=10, profiles="all", operation="new")
        found = []
        for row in ROWS:
            for name, size in zip(("length", "r"), row, strict=True):
                try:
                    cmd.parameters.change(name=name, expression=f"{size} mm")
                except solidcraft.SolidCraftError:
                    return "refused"
            found.append(round(design.measure()["total"]["volume_mm3"], 2))
        return found


def _rounded(sketch, corner):
    sketch.rectangle.rounded(p0=corner, p1=["length", 20], radius="r")


def _lines(sketch, is_first):
    """Draw four lines of 80 and 40 mm, and make the corners round."""
    corners = [[0, 0], [80, 0], [80, 40], [0, 40]]
    ids = ["a", "b", "c", "d"]
    for number, name in enumerate(ids):
        points = [corners[number], corners[(number + 1) % 4]]
        sketch.line(points=points, ids=[name])
    ends = {"entities": [f"{name}.end" for name in ids], "fixed": True}
    if is_first:
        sketch.constraint.fix(**ends)
    for number, name in enumerate(ids):
        sketch.fillet(a=name, b=ids[(number + 1) % 4], radius="r")
    if not is_first:
        sketch.constraint.fix(**ends)
