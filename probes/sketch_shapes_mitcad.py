"""Draw a slot, an ellipse, a rounded rectangle and a polygon in MitCAD.

---
id: PROBE-SHAPE-02
question: Which 2D shapes does MitCAD draw with one command?
program: mitcad
version: 0.98.0
conclusion: >-
  A slot between two centers or along an arc, an ellipse, a rounded rectangle and a
  regular polygon, also one with an odd number of sides. A slot without a length is
  refused.
---
"""

import math

from cbf.backends import Command, MitCad
from cbf.errors import BackendError

PLANE = {"origin": [0, 0, 0], "x_axis": [1, 0, 0], "y_axis": [0, 1, 0]}
EXPECTED = {
    "slot between two centers": round((20 * 8 + math.pi * 4**2) * 10, 3),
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
    slot = {"mode": "center_to_center", "a": [-10, 0], "width": 8}
    around = {"mode": "arc", "center": [0, 0], "start": [20, 0], "end": [0, 20]}
    ellipse = {"center": [0, 0], "minor_radius": 15}
    box = {"mode": "center", "center": [0, 0], "corner": [30, 20]}
    polygon = {"center": [0, 0], "vertex": [0, 6.5], "inscribed": False}
    half = "rounded rectangle, radius of half the width"
    return {
        "slot between two centers": _volume("slot", b=[10, 0], **slot),
        "slot along an arc": _volume("slot", width=8, **around),
        "slot as long as it is wide": _volume("slot", b=[-10, 0], **slot),
        "ellipse": _volume("ellipse", major=[30, 0], **ellipse),
        "ellipse with equal sides": _volume("ellipse", major=[15, 0], **ellipse),
        "rounded rectangle": _volume("rectangle", radius=5, **box),
        half: _volume("rectangle", radius=20, **box),
        "six sides, 13 across the flats": _volume("polygon", sides=6, **polygon),
        "five sides, 6.5 to each": _volume("polygon", sides=5, **polygon),
    }


def _volume(shape, **size):
    """Draw one shape and extrude it 10 mm."""
    empty = {"entities": [], "constraints": [], "dimensions": []}
    sketch = {"type": "sketch", "plane": "xy", "frame": PLANE, **empty}
    try:
        with MitCad() as cad:
            cad.send([_add("F1", sketch)])
            cad.design.run(Command(f"sketch.{shape}", {"sketch": "F1", **size}))
            regions = cad.design.query("profiles", sketch="F1")
            profiles = [{"sketch": "F1", "region": one["region"]} for one in regions]
            extent = {"type": "distance", "distance": 10}
            solid = {"type": "extrude", "operation": "new_body", "extent": extent}
            cad.send([_add("F2", {**solid, "profiles": profiles, "flip": False})])
            return round(sum(one.volume for one in cad.measure()), 3)
    except BackendError:
        return "refused"


def _add(uid, definition):
    return Command("add_feature", {"uid": uid, "def": definition})
