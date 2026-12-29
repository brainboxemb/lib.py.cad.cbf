"""Make holes with the hole command of SolidCraft.

---
id: PROBE-HOLE-01
question: Which holes does SolidCraft make itself, and what do they need for a place?
program: solidcraft
version: 0.77.0
conclusion: >-
  All of them, in one command. A place is a point on a face; several places need a
  sketch with points. A hole beside the face is refused. A blind hole is flat unless its
  type is drilled; then the angle is free. A thread gets the drill of the standard, 5 mm
  for M6, and accepts 4.918 mm. Other bodies in the way are drilled too, unless we name
  the body. It knows the sizes for screws, but its counterbore for M6 is 0.1 mm deeper
  than that of MitCAD.
---
"""

import math

import solidcraft


def _round(diameter, depth):
    return math.pi / 4 * diameter**2 * depth


EXPECTED = {
    "through": round(_round(8, 10), 3),
    "blind, flat": round(_round(8, 5), 3),
    "blind, point of 118 degrees": 291.597,
    "blind, point of 60 (it goes through) and 135 degrees": [364.908, 279.088],
    "counterbore": round(_round(5, 6) + _round(10, 4), 3),
    "countersink": 261.799,
    "from the side": round(_round(4, 60), 3),
    "three holes in one command": round(3 * _round(5, 10), 3),
    "half over the edge": round(_round(8, 10) / 2, 3),
    "beside the face": "refused",
    "thread M6": round(_round(5, 10), 3),
    "thread M6, 4.918 mm": round(_round(4.918, 10), 3),
    "thread M6, modeled": 229.572,
    "a second body below": [502.655, 502.655],
    "a second body below, one named": [0.0, 502.655],
    "faces of a counterbore": ["F2:bore:side:0", "F2:cbore:base", "F2:cbore:side:0"],
    "clearance for M6": {"close": 6.4, "normal": 6.6, "loose": 7.0},
    "volume of a counterbore for M6": 737.457,
}


def observe():
    bore = {"type": "counterbore", "cb_diameter": 10, "cb_depth": 4}
    sink = {"type": "countersink", "cs_diameter": 10, "cs_angle": 90}
    fits = ("close", "normal", "loose")
    return {
        "through": _removed(diameter=8),
        "blind, flat": _removed(diameter=8, depth=5),
        "blind, point of 118 degrees": _removed(diameter=8, depth=5, type="drilled"),
        "blind, point of 60 (it goes through) and 135 degrees": [
            _removed(diameter=8, depth=5, type="drilled", tip_angle=angle)
            for angle in (60, 135)
        ],
        "counterbore": _removed(diameter=5, **bore),
        "countersink": _removed(diameter=5, **sink),
        "from the side": _removed(position=[30, 0, 5], diameter=4),
        "three holes in one command": _three_holes(),
        "half over the edge": _removed(position=[30, 0, 10], diameter=8),
        "beside the face": _removed(position=[50, 0, 10], diameter=8),
        "thread M6": _removed(thread="M6"),
        "thread M6, 4.918 mm": _removed(thread="M6", diameter=4.918),
        "thread M6, modeled": _removed(thread="M6", modeled=True),
        "a second body below": _two_bodies(),
        "a second body below, one named": _two_bodies(targets=["Plate"]),
        "faces of a counterbore": _faces(diameter=5, **bore),
        "clearance for M6": {
            fit: _diameter(_removed(clearance="M6", fit=fit)) for fit in fits
        },
        "volume of a counterbore for M6": _removed(clearance="M6", head="ISO 4762"),
    }


def _plate(design, name="Plate", z=0):
    size = {"length": 60, "width": 40, "height": 10}
    corner = [-30, -20, z]
    design.cmd.solid.box(**size, corner=corner, operation="new", body_name=name)


def _removed(position=(10, 0, 10), **options):
    """Return the volume that a hole takes out of a plate of 60 x 40 x 10."""
    with solidcraft.headless() as design:
        _plate(design)
        try:
            design.cmd.solid.hole(position=list(position), **options)
        except solidcraft.SolidCraftError:
            return "refused"
        return _taken(design)[0]


def _taken(design):
    bodies = design.measure()["bodies"]
    return sorted(round(24000 - body["volume_mm3"], 3) for body in bodies)


def _three_holes():
    axes = {"x_dir": [1, 0, 0], "y_dir": [0, 1, 0]}
    with solidcraft.headless() as design:
        _plate(design)
        sketch = design.cmd.sketch
        sketch.create(plane={"origin": [0, 0, 10], **axes})
        for x in (-20, 0, 20):
            sketch.point(point=[x, 0])
        sketch.finish()
        design.cmd.solid.hole(sketch="Sketch1", diameter=5, targets=["Plate"])
        return _taken(design)[0]


def _two_bodies(**options):
    """Drill through a plate with a second plate 10 mm below it."""
    with solidcraft.headless() as design:
        _plate(design)
        _plate(design, "Lower", -20)
        design.cmd.solid.hole(position=[10, 0, 10], diameter=8, **options)
        return _taken(design)


def _faces(**options):
    with solidcraft.headless() as design:
        _plate(design)
        design.cmd.solid.hole(position=[10, 0, 10], **options)
        names = [one["name"] for one in design.body_topology(body="Plate")["faces"]]
        return sorted(name for name in names if name.startswith("F2"))


def _diameter(volume):
    return round(math.sqrt(volume / 10 / math.pi * 4), 3)
