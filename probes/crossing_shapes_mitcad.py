"""Extrude shapes that cross in one sketch, in MitCAD.

---
id: PROBE-SKETCH-04
question: What does an extrude make of shapes in one sketch that cross or are apart?
program: mitcad
version: 0.86.0
conclusion: >-
  Shapes that cross become one solid without walls inside. Shapes that are apart become
  a body each, so they need a combine to stay one body.
---
"""

from cbf.backends import MitCad

EXPECTED = {
    "crossing": {"bodies": 1, "area": 2557.079633, "walls": 6},
    "apart": {"bodies": 2, "area": 100.530965, "walls": 2},
}
CORNERS = [[-30, -20], [30, -20], [30, 20], [-30, 20]]


def observe():
    rectangle = [
        *(
            {"id": f"p{n}", "type": "point", "at": at}
            for n, at in enumerate(CORNERS, 1)
        ),
        *(
            {
                "id": f"c{n + 4}",
                "type": "line",
                "start": f"p{n}",
                "end": f"p{n % 4 + 1}",
            }
            for n in (1, 2, 3, 4)
        ),
    ]
    return {
        "crossing": _extrude(rectangle + _circle(9, 30, 10)),
        "apart": _extrude(_circle(1, -15, 4) + _circle(3, 15, 4)),
    }


def _circle(number, x, radius):
    center = {"id": f"p{number}", "type": "point", "at": [x, 0]}
    circle = {"type": "circle", "center": center["id"], "radius": radius}
    return [center, {"id": f"c{number + 1}", **circle}]


def _extrude(entities):
    sketch = {"type": "sketch", "plane": "xy", "entities": entities}
    with MitCad() as cad:
        _add(cad, "F1", {**sketch, "constraints": [], "dimensions": []})
        areas = cad.query({"query": "profiles", "sketch": "F1"})
        extrude = {
            "type": "extrude",
            "operation": "new_body",
            "profiles": [{"sketch": "F1", "region": area["region"]} for area in areas],
            "extent": {"type": "distance", "distance": 1},
            "flip": False,
        }
        _add(cad, "F2", extrude)
        bodies = [body["uid"] for body in cad.query({"query": "bodies"})]
        names = [
            face["names"][0]
            for body in bodies
            for face in cad.query({"query": "faces", "body": body})
        ]
        return {
            "bodies": len(bodies),
            "area": round(sum(solid.volume for solid in cad.measure()), 6),
            "walls": sum(":side(" in name for name in names),
        }


def _add(cad, uid, definition):
    """Add a feature without the help of the backend, which would join the bodies."""
    feature = {"cmd": "add_feature", "uid": uid, "def": definition}
    cad.tool("model_command", command=[feature], timeline="none", hints=False)
