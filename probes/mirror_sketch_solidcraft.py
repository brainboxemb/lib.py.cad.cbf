"""Mirror curves on a sketch in SolidCraft, also together with a pattern.

---
id: PROBE-MIRROR-03
question: Can a sketch mirror curves about any line, also those of a pattern?
program: solidcraft
version: 0.76.0
conclusion: >-
  Yes. About an axis of the sketch, or about a construction line that we draw first.
  A mirror of a pattern works, and so does a pattern of a mirror.
---
"""

import math

import solidcraft

SLOT = {"p0": [10, 0], "p1": [30, 0], "width": 8}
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


def _mirror(design, curves):
    _run(design, "sketch.mirror", entities=curves, line="y")


def _mirror_slanted(design, curves):
    points = {"start": [0, 0], "end": [10, 10]}
    made = _run(design, "sketch.line", points=[*points.values()])
    line = made["created"]["curves"][0]
    _run(design, "sketch.construction", curves=[line], value=True)
    _run(design, "sketch.mirror", entities=curves, line=line)


def _repeat(design, curves):
    way = {"count": 3, "spacing": 12, "dir": [0, 1]}
    _run(design, "sketch.pattern.rectangular", entities=curves, **way)


def _size(*changes):
    """Draw a slot, change the sketch, and extrude every area 10 mm.

    Return the volume, and the lowest and highest x and y.
    """
    axes = {"x_dir": [1, 0, 0], "y_dir": [0, 1, 0]}
    with solidcraft.headless() as design:
        _run(design, "sketch.create", plane={"origin": [0, 0, 0], **axes})
        _run(design, "sketch.slot.center_to_center", **SLOT)
        for change in changes:
            change(design, _curves(design))
        _run(design, "sketch.finish")
        _run(design, "solid.extrude", sketch="Sketch1", distance=10)
        bodies = design.measure()["bodies"]
    low = [round(min(one["bbox"]["min"][axis] for one in bodies)) for axis in (0, 1)]
    high = [round(max(one["bbox"]["max"][axis] for one in bodies)) for axis in (0, 1)]
    return [round(sum(one["volume_mm3"] for one in bodies), 3), *low, *high]


def _curves(design):
    """Return the ids of the outlines; a mirror line made by SolidCraft is left out."""
    curves = _run(design, "sketch.inspect")["curves"]
    return [one["id"] for one in curves if not one.get("construction")]


def _run(design, name, **params):
    return design.call_command(id=name, params=params)
