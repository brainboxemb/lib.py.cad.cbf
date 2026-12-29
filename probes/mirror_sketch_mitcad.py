"""Mirror curves on a sketch in MitCAD, also together with a pattern.

---
id: PROBE-MIRROR-04
question: Can a sketch mirror curves about any line, also those of a pattern?
program: mitcad
version: 0.98.0
conclusion: >-
  Yes. About an axis of the sketch, or about a construction line that we draw first.
  A mirror of a pattern works, and so does a pattern of a mirror.
---
"""

import math

from cbf.backends import Command, MitCad

PLANE = {"origin": [0, 0, 0], "x_axis": [1, 0, 0], "y_axis": [0, 1, 0]}
SLOT = {"mode": "center_to_center", "a": [10, 0], "b": [30, 0], "width": 8}
VOLUME = (20 * 8 + math.pi * 4**2) * 10
EXPECTED = {
    "about y": [round(2 * VOLUME, 3), -34, -4, 34, 4],
    "about a slanted line": [round(2 * VOLUME, 3), -4, -4, 34, 34],
    "a pattern, then a mirror": [round(6 * VOLUME, 3), -34, -4, 34, 28],
    "a mirror, then a pattern": [round(6 * VOLUME, 3), -34, -4, 34, 28],
}


def observe():
    return {
        "about y": _size(_mirror),
        "about a slanted line": _size(_mirror_slanted),
        "a pattern, then a mirror": _size(_repeat, _mirror),
        "a mirror, then a pattern": _size(_mirror, _repeat),
    }


def _mirror(cad, curves):
    return _run(cad, "sketch.mirror", entities=curves, axis="y")


def _mirror_slanted(cad, curves):
    made = _run(cad, "sketch.add_line", start=[0, 0], end=[10, 10], construction=True)
    return _run(cad, "sketch.mirror", entities=curves, axis=_curves(made)[0])


def _repeat(cad, curves):
    way = {"count": [3, 1], "spacing": [12, 1], "direction": [0, 1]}
    return _run(cad, "sketch.rectangular_pattern", entities=curves, **way)


def _size(*changes):
    """Draw a slot, change the sketch, and extrude every area 10 mm.

    Return the volume, and the lowest and highest x and y.
    """
    empty = {"entities": [], "constraints": [], "dimensions": []}
    sketch = {"type": "sketch", "plane": "xy", "frame": PLANE, **empty}
    with MitCad() as cad:
        cad.send([_add("F1", sketch)])
        curves = _curves(_run(cad, "sketch.slot", **SLOT))
        for change in changes:
            curves += _curves(change(cad, curves))
        regions = cad.design.query("profiles", sketch="F1")
        profiles = [{"sketch": "F1", "region": one["region"]} for one in regions]
        extent = {"type": "distance", "distance": 10}
        solid = {"type": "extrude", "operation": "new_body", "extent": extent}
        cad.send([_add("F2", {**solid, "profiles": profiles, "flip": False})])
        solids = cad.measure()
    low = [round(min(one.minimum[axis] for one in solids)) for axis in (0, 1)]
    high = [round(max(one.maximum[axis] for one in solids)) for axis in (0, 1)]
    return [round(sum(one.volume for one in solids), 3), *low, *high]


def _curves(made):
    return [one for one in made if one.startswith("c")]


def _run(cad, name, **params):
    return cad.design.run(Command(name, {"sketch": "F1", **params}))["made"]


def _add(uid, definition):
    return Command("add_feature", {"uid": uid, "def": definition})
