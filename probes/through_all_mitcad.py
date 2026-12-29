"""Cut a sketch through everything in MitCAD.

---
id: PROBE-THROUGH-02
question: What does an extrude through everything cut, and what when it hits nothing?
program: mitcad
version: 0.98.0
conclusion: >-
  It starts at the sketch, so one direction leaves what is on the other side. One switch
  adds that side. A drawing that hits nothing is refused, and the text of the error
  depends on where the drawing lies.
---
"""

from cbf import Box
from cbf.backends import Command, MitCad
from cbf.errors import BackendError

MISSES = ("does not cut into any", "no bodies in the extrude direction")

EXPECTED = {
    "up": 160.0,
    "down": 160.0,
    "both sides": 320.0,
    "beside the plates": MISSES[0],
    "above the plates": MISSES[1],
}


def observe():
    return {
        "up": _cut(flip=False),
        "down": _cut(flip=True),
        "both sides": _cut(flip=False, both=True),
        "beside the plates": _cut(flip=True, x=50),
        "above the plates": _cut(flip=False, z=40),
    }


def _cut(flip, both=False, x=0, z=10):
    """Return what a drawing of 4 x 4 takes out of two plates, below and above z=10."""
    places = [[x - 2, -2], [x + 2, -2], [x + 2, 2], [x - 2, 2]]
    points = [
        {"id": f"p{number}", "type": "point", "at": place}
        for number, place in enumerate(places, 5)
    ]
    lines = [
        {"id": f"c{n}", "type": "line", "start": f"p{n + 4}", "end": f"p{n % 4 + 5}"}
        for n in (1, 2, 3, 4)
    ]
    axes = {"x_axis": [1, 0, 0], "y_axis": [0, 1, 0]}
    sketch = {"type": "sketch", "plane": "xy", "frame": {"origin": [0, 0, z], **axes}}
    empty = {"constraints": [], "dimensions": []}
    plate = Box(60, 40, 10).at(z=5)
    with MitCad() as cad:
        cad.send(cad.translate((plate + plate.copy().move(z=20)).node))
        cad.send([_feature("F8", {**sketch, "entities": [*points, *lines], **empty})])
        (region,) = cad.design.query("profiles", sketch="F8")
        cut = {
            "type": "extrude",
            "profiles": [{"sketch": "F8", "region": region["region"]}],
            "extent": {"type": "through_all", "both_sides": both},
            "flip": flip,
            "operation": "cut",
            "participants": cad.design.bodies(),
        }
        try:
            # The design runs it, because the builder would replace the error.
            cad.design.run(_feature("F9", cut))
        except BackendError as error:
            return next((text for text in MISSES if text in str(error)), str(error))
        return round(48000 - sum(solid.volume for solid in cad.measure()), 3)


def _feature(uid, definition):
    return Command("add_feature", {"uid": uid, "def": definition})
