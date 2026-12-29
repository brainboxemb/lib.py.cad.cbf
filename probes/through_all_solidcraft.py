"""Cut a sketch through everything in SolidCraft.

---
id: PROBE-THROUGH-01
question: What does an extrude through everything cut, and what when it hits nothing?
program: solidcraft
version: 0.77.0
conclusion: >-
  It starts at the sketch, so one direction leaves what is on the other side. A second
  switch adds that side. A drawing beside the body gives only a warning. With several
  bodies there is also a warning for each body that is missed. When it splits a body,
  the next cut misses the piece that got another name.
---
"""

import solidcraft

HOLE = [-2, -2, 2, 2]
ACROSS = [-2, -30, 2, 30]
WARNING = "the cut removes no material"

EXPECTED = {
    "up from the lower plate": {"removed": [0.0, 160.0], "warning": True},
    "down from the lower plate": {"removed": [0.0, 160.0], "warning": True},
    "both sides": {"removed": [160.0, 160.0], "warning": False},
    "beside the plates": {"removed": [0.0, 0.0], "warning": True},
    "second cut after a split": [5040.0, 5040.0, 11200.0],
}


def observe():
    down = {"direction": "negative"}
    return {
        "up from the lower plate": _cut(HOLE),
        "down from the lower plate": _cut(HOLE, **down),
        "both sides": _cut(HOLE, through_all2=True),
        "beside the plates": _cut([50, 0, 54, 4], through_all2=True),
        "second cut after a split": _cut_twice(),
    }


def _cut(corners, **options):
    """Cut two plates of 60 x 40 x 10 with a sketch between them, at z=10."""
    with solidcraft.headless() as design:
        _plate(design, "Lower", 0)
        _plate(design, "Upper", 20)
        result = _through(design, corners, ["Lower", "Upper"], **options)
        bodies = design.measure()["bodies"]
        removed = sorted(round(24000 - body["volume_mm3"], 3) for body in bodies)
        return {"removed": removed, "warning": WARNING in (result.get("warning") or "")}


def _cut_twice():
    """Split a plate, and cut a slot across both pieces while naming only one."""
    with solidcraft.headless() as design:
        _plate(design, "Lower", 0)
        for corners in (ACROSS, [-40, -2, 40, 2]):
            _through(design, corners, ["Lower"], direction="negative")
        bodies = design.measure()["bodies"]
        return sorted(round(body["volume_mm3"], 3) for body in bodies)


def _plate(design, name, z):
    size = {"length": 60, "width": 40, "height": 10}
    corner = [-30, -20, z]
    design.cmd.solid.box(**size, corner=corner, operation="new", body_name=name)


def _through(design, corners, targets, **options):
    left, front, right, back = corners
    axes = {"x_dir": [1, 0, 0], "y_dir": [0, 1, 0]}
    points = [[left, front], [right, front], [right, back], [left, back]]
    design.cmd.sketch.create(plane={"origin": [0, 0, 10], **axes})
    design.cmd.sketch.line(points=points, closed=True)
    design.cmd.sketch.finish()
    return design.cmd.solid.extrude(
        through_all=True, profiles="all", operation="cut", targets=targets, **options
    )
