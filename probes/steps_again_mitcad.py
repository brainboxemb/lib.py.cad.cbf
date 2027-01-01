"""Try steps in MitCAD.

---
id: PROBE-MIRROR-90
question: Does it work?
program: mitcad
version: 0.98.0
conclusion: >-
  Temporary.
---
"""
import json
from dataclasses import replace
from cbf import *
from cbf.backends import Command, MitCad
EXPECTED = {"all": ""}
out = []


def attempt(name, work):
    try:
        out.append(f"{name}: {json.dumps(work(), default=str)[:1500]}")
    except Exception as error:
        out.append(f"{name}: {type(error).__name__} {str(error)[:1500]}")


def observe():
    p = Box(100, 40, 10)
    with MitCad() as cad:
        cad.send(cad.translate(p.node))
        run = cad.design.run
        box = {"type": "box", "plane": {"origin": [300, 0, 0], "normal": [0, 0, 1], "x_axis": [1, 0, 0]}, "corner": [0, 0], "length": 5, "width": 5, "height": 5, "symmetric": False, "operation": "cut", "participants": ["F1.b0"]}
        attempt("miss", lambda: run(Command("add_feature", {"uid": "F2", "def": box})))
        attempt("bogus", lambda: run(Command("bogus", {})))
        for name in ("delete_feature", "delete_features", "remove_feature"):
            for key, value in (("uid", "F2"), ("feature", "F2"), ("features", ["F2"])):
                attempt(f"{name} {key}", lambda: run(Command(name, {key: value})))
        attempt("features", lambda: cad.design.query("features"))
        attempt("again", lambda: run(Command("add_feature", {"uid": "F2", "def": {**box, "operation": "new_body", "participants": []}})))
    with Sketch(p.top) as s:
        Outline(-28, -15).right(14).up(5).left(8).up(9).left(6).close()
    o = s.extrude(through_all=True)
    m = p - o.mirror(Plane.YZ)
    for flip in (True, False):
        def go():
            with MitCad() as cad:
                cs = cad.translate(m.node)
                last = cs[-1].params["def"]
                out.append(str(last) + str([c.params["def"].get("frame") for c in cs if "def" in c.params]))
                cs[-1] = replace(cs[-1], params={**cs[-1].params, "def": {**last, "flip": flip}})
                cad.send(cs)
                return sum(x.volume for x in cad.measure())
        attempt(f"flip {flip}", go)
    return {"all": " | ".join(out).replace("\n", " ")}
