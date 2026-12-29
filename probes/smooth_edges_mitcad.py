"""Ask MitCAD which edges are smooth.

---
id: PROBE-SMOOTH-02
question: Can the program tell where two faces run on into each other?
program: mitcad
version: 0.86.0
conclusion: >-
  Yes. The query edge_continuity gives a class for every edge: g0 where the faces meet
  at an angle, g1 or g2 where they run on. A seam, where a round face meets itself, is
  g2.
---
"""

from cbf import Box, Cylinder, Edges
from cbf.backends import MitCad

EXPECTED = {
    "box with one round edge": {"g0": 13, "g1": 2, "g2": 0},
    "cylinder": {"g0": 2, "g1": 0, "g2": 1},
}


def observe():
    box = Box(30, 20, 10)
    corner = Edges.between(box.right, box.back)
    return {
        "box with one round edge": _classes(box.fillet(4, corner)),
        "cylinder": _classes(Cylinder(d=8, h=10)),
    }


def _classes(solid):
    with MitCad() as cad:
        cad.send(cad.translate(solid.node))
        (body,) = cad.design.bodies()
        asked = {"bodies": [{"body": body}], "angle": 1}
        counts = cad.design.query("edge_continuity", **asked)["counts"]
        return {name: counts[name] for name in ("g0", "g1", "g2")}
