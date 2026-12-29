"""Put the points of a hole on a sketch in MitCAD, also beside the face.

---
id: PROBE-HOLE-04
question: What does MitCAD do with a hole when its point is beside the face?
program: mitcad
version: 0.98.0
conclusion: >-
  It is refused only when no hole of the feature hits anything. Above a groove it
  drills on, and measures the depth from the sketch. The distance between a point of
  the sketch and the face tells it before the hole, also when the face was split and
  we give its old name. A wide hole leaves two bodies.
---
"""

import math

from cbf import Box
from cbf.backends import Command, MitCad
from cbf.errors import BackendError

FRAME = {"origin": [0, 0, 10], "x_axis": [1, 0, 0], "y_axis": [0, 1, 0]}
BLIND = {"extent": {"type": "distance", "depth": 5}, "flat": True}
EXPECTED = {
    "on the face": 98.175,
    "beside the face": "refused",
    "one on the face and one beside it": 98.175,
    "above a groove of 2 deep": round(math.pi * 3, 3),
    "distance on the face": 0.0,
    "distance beside the face": 20.0,
    "distance above a groove": 2.0,
    "bodies after a hole that is wider than the plate": 2,
}


def observe():
    return {
        "on the face": _removed([10, 0]),
        "beside the face": _removed([50, 0]),
        "one on the face and one beside it": _removed([10, 0], [50, 0]),
        "above a groove of 2 deep": _removed([0, 0], groove=True, diameter=2),
        "distance on the face": _distance([10, 0]),
        "distance beside the face": _distance([50, 0]),
        "distance above a groove": _distance([0, 0], groove=True),
        "bodies after a hole that is wider than the plate": _pieces(),
    }


def _start(cad, points, groove=False):
    """Make a plate of 60 x 40 x 10, and a sketch with points on its top."""
    plate = Box(60, 40, 10).at(z=5)
    if groove:
        plate = plate - Box(4, 50, 4).at(z=10)
    cad.send(cad.translate(plate.node))
    entities = [
        {"id": f"p{number}", "type": "point", "at": point}
        for number, point in enumerate(points, 1)
    ]
    sketch = {"type": "sketch", "plane": "xy", "frame": FRAME, "entities": entities}
    empty = {"constraints": [], "dimensions": []}
    cad.send([Command("add_feature", {"uid": "F8", "def": {**sketch, **empty}})])


def _drill(cad, count, diameter=5, **options):
    names = [f"p{number}" for number in range(1, count + 1)]
    hole = {
        "type": "hole",
        "placement": {"type": "sketch_points", "sketch": "F8", "points": names},
        "diameter": diameter,
        "participants": ["F1.b0"],
        **options,
    }
    # The design runs it, because the builder would check the points first.
    cad.design.run(Command("add_feature", {"uid": "F9", "def": hole}))


def _volume(cad):
    return sum(one.volume for one in cad.measure())


def _removed(*points, groove=False, diameter=5):
    try:
        with MitCad() as cad:
            _start(cad, points, groove)
            before = _volume(cad)
            _drill(cad, len(points), diameter, **BLIND)
            return round(before - _volume(cad), 3)
    except BackendError:
        return "refused"


def _distance(point, groove=False):
    with MitCad() as cad:
        _start(cad, [point], groove)
        face, place = {"body": "F1.b0", "face": "F1:top"}, {"sketch": "F8"}
        answer = cad.design.query("measure", a=face, b={**place, "point": "p1"})
        return round(answer["between"]["distance"], 6)


def _pieces():
    with MitCad() as cad:
        _start(cad, [[0, 0]])
        _drill(cad, 1, diameter=50, extent={"type": "through_all"})
        return len(cad.measure())
