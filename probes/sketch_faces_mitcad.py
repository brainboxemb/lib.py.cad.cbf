"""See which line of a sketch made a face, in MitCAD.

---
id: PROBE-SKETCH-02
question: Does a face of an extrude or a revolve tell which line of the sketch made it?
program: mitcad
version: 0.86.0
conclusion: >-
  Yes. The name of the face starts with the id that we gave the line in the sketch, for
  an extrude and for a revolve. The ids of the lines beside it follow between brackets.
  The ends of an extrude are start and end.
---
"""

from cbf.backends import Command, MitCad

OUTLINE = [[5, 0], [25, 0], [25, 8], [5, 20]]
LINES = ["F2:side(c1", "F2:side(c2", "F2:side(c3", "F2:side(c4"]
EXPECTED = {
    "faces of an extrude": ["F2:end(r{c1", *LINES, "F2:start(r{c1"],
    "faces of a revolve": LINES,
}


def observe():
    distance = {"type": "distance", "distance": 10}
    return {
        "faces of an extrude": _faces(type="extrude", extent=distance, flip=False),
        "faces of a revolve": _faces(type="revolve", extent={"type": "full"}, axis="z"),
    }


def _faces(**definition):
    points = [
        {"id": f"p{number}", "type": "point", "at": place}
        for number, place in enumerate(OUTLINE, 5)
    ]
    lines = [
        {"id": f"c{n}", "type": "line", "start": f"p{n + 4}", "end": f"p{n % 4 + 5}"}
        for n in (1, 2, 3, 4)
    ]
    sketch = {"type": "sketch", "plane": "xz", "entities": [*points, *lines]}
    empty = {"constraints": [], "dimensions": []}
    with MitCad() as cad:
        cad.send([_feature("F1", {**sketch, **empty})])
        (region,) = cad.query({"query": "profiles", "sketch": "F1"})
        profile = {"sketch": "F1", "region": region["region"]}
        solid = {"operation": "new_body", "profiles": [profile], **definition}
        cad.send([_feature("F2", solid)])
        faces = cad.query({"query": "faces", "body": "F2.b0"})
        return sorted(face["names"][0].split("[")[0] for face in faces)


def _feature(uid, definition):
    return Command("add_feature", {"uid": uid, "def": definition})
