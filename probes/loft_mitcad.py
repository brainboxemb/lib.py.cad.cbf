"""Go from one sketch to another in MitCAD.

---
id: PROBE-LOFT-02
question: What solid does MitCAD make between sketches, and how is each face called?
program: mitcad
version: 0.98.0
conclusion: >-
  One feature does it. Between two rectangles or two circles the volume is as
  calculated. Round corners only come out right with tangent_edges=keep; otherwise lines
  and arcs become one wall, which is another solid. Two sketches in one
  plane give a body without volume and no error. The ends are called start and end, and
  a wall has the name of the curve on the first sketch.
---
"""

from cbf import Circle, Plane, Rectangle, Sketch
from cbf.backends import Command, MitCad

EXPECTED = {
    "square 40 to square 20": 28000.0,
    "circle 40 to circle 20": 21991.149,
    "square 40 to circle 20": 26344.123,
    "slim, with round corners": 620.516,
    "slim, with round corners, tangent edges merged": 555.013,
    "both in one plane": 0.0,
    "faces": ["end", "side", "start"],
}


def observe():
    square, circle = _draw(Rectangle, 40, 40), _draw(Circle, d=40)
    small, low = _draw(Rectangle, 20, 20, z=30), _draw(Rectangle, 20, 20)
    small_circle = _draw(Circle, d=20, z=30)
    slim = [
        _draw(Rectangle, 2.3, 80, radius=1),
        _draw(Rectangle, 1.5, 80, radius=0.74, z=4.1),
    ]
    return {
        "square 40 to square 20": _loft(square, small),
        "circle 40 to circle 20": _loft(circle, small_circle),
        "square 40 to circle 20": _loft(square, small_circle),
        "slim, with round corners": _loft(*slim),
        "slim, with round corners, tangent edges merged": _loft(*slim, edges="merge"),
        "both in one plane": _loft(square, low),
        "faces": _loft(circle, small_circle, read=_faces),
    }


def _draw(shape, *sizes, z=0, **options):
    with Sketch(Plane.XY.offset(z)) as sketch:
        shape(*sizes, **options)
    return sketch


def _volume(cad):
    return round(cad.measure()[0].volume, 3)


def _faces(cad):
    faces = cad.design.query("faces", body="F9.b0")
    return sorted(face["names"][0].split(":")[1].split("(")[0] for face in faces)


def _loft(*sketches, edges="keep", read=_volume):
    with MitCad() as cad:
        sections = []
        for number, sketch in enumerate(sketches, 1):
            uid = f"F{number}"
            _put(cad, sketch, uid)
            area = cad.design.query("profiles", sketch=uid)[0]["region"]
            sections.append({"type": "profile", "sketch": uid, "region": area})
        definition = {
            "type": "loft",
            "sections": sections,
            "tangent_edges": edges,
            "operation": "new_body",
        }
        cad.design.run(Command("add_feature", {"uid": "F9", "def": definition}))
        return read(cad)


def _put(cad, sketch, uid):
    """Draw as CBF does it for an extrude, without that extrude."""
    for command in cad.translate(sketch.extrude(1).node)[:-1]:
        params = {
            name: uid if name in ("uid", "sketch") else value
            for name, value in command.params.items()
        }
        cad.design.run(Command(command.name, params))
