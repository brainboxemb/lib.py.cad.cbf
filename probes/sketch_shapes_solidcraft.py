"""Draw a slot, an ellipse, a rounded rectangle and a polygon in SolidCraft.

---
id: PROBE-SHAPE-01
question: Which 2D shapes does SolidCraft draw with one command?
program: solidcraft
version: 0.76.0
conclusion: >-
  A slot between two centers, by its full length or along an arc, an ellipse, a rounded
  rectangle and a regular polygon, also one with an odd number of sides. A slot must be
  longer than it is wide, and a corner radius less than half the shorter side.
---
"""

import math

import solidcraft

EXPECTED = {
    "slot between two centers": round((20 * 8 + math.pi * 4**2) * 10, 3),
    "slot by its full length": round((20 * 8 + math.pi * 4**2) * 10, 3),
    "slot along an arc": round((10 * math.pi * 8 + math.pi * 4**2) * 10, 3),
    "slot as long as it is wide": "refused",
    "ellipse": round(math.pi * 30 * 15 * 10, 3),
    "ellipse with equal sides": round(math.pi * 15**2 * 10, 3),
    "rounded rectangle": round((60 * 40 - (4 - math.pi) * 5**2) * 10, 3),
    "rounded rectangle, radius of half the width": "refused",
    "six sides, 13 across the flats": round(6 * 6.5**2 * math.tan(math.pi / 6) * 10, 3),
    "five sides, 6.5 to each": round(5 * 6.5**2 * math.tan(math.pi / 5) * 10, 3),
}


def observe():
    ends = {"p0": [-10, 0], "p1": [10, 0], "width": 8}
    full = {"p0": [-14, 0], "p1": [14, 0], "width": 8}
    short = {"p0": [-4, 0], "p1": [4, 0], "width": 8}
    around = {"center": [0, 0], "start": [20, 0], "sweep": 90, "width": 8}
    ellipse = {"center": [0, 0], "minor_radius": 15}
    box = {"p0": [-30, -20], "p1": [30, 20]}
    polygon = {"center": [0, 0], "radius": 6.5}
    half = "rounded rectangle, radius of half the width"
    return {
        "slot between two centers": _volume("slot.center_to_center", **ends),
        "slot by its full length": _volume("slot.overall", **full),
        "slot along an arc": _volume("slot.arc_center", **around),
        "slot as long as it is wide": _volume("slot.overall", **short),
        "ellipse": _volume("ellipse", major=[30, 0], **ellipse),
        "ellipse with equal sides": _volume("ellipse", major=[15, 0], **ellipse),
        "rounded rectangle": _volume("rectangle.rounded", radius=5, **box),
        half: _volume("rectangle.rounded", radius=20, **box),
        "six sides, 13 across the flats": _volume(
            "polygon.circumscribed", sides=6, **polygon
        ),
        "five sides, 6.5 to each": _volume("polygon.circumscribed", sides=5, **polygon),
    }


def _volume(shape, **size):
    """Draw one shape and extrude it 10 mm."""
    axes = {"x_dir": [1, 0, 0], "y_dir": [0, 1, 0]}
    with solidcraft.headless() as design:
        _run(design, "sketch.create", plane={"origin": [0, 0, 0], **axes})
        try:
            _run(design, f"sketch.{shape}", **size)
        except solidcraft.SolidCraftError:
            return "refused"
        _run(design, "sketch.finish")
        _run(design, "solid.extrude", sketch="Sketch1", distance=10)
        return round(design.measure()["total"]["volume_mm3"], 3)


def _run(design, name, **params):
    return design.call_command(id=name, params=params)
