"""Mirror bodies in MitCAD, and use the mirror image.

---
id: PROBE-MIRROR-02
question: Does a mirror give a second body, about any plane, with readable names?
program: mitcad
version: 0.98.0
conclusion: >-
  Yes, about an origin plane or any plane with a point and a direction. The image is a
  body of its own, also when it overlaps the first one, and it stays when the first
  one is removed. The name of its face holds the
  name of the first one, as in F2:inst1(F1:top), the same as in a pattern.
---
"""

from cbf import ir
from cbf.backends import Command, MitCad
from cbf.backends.mitcad.shapes import shape
from cbf.ir import Frame

EXPECTED = {
    "about YZ": [[-15, 0, 0, -5, 20, 5], [5, 0, 0, 15, 20, 5]],
    "about a plane at x=20": [[5, 0, 0, 15, 20, 5], [25, 0, 0, 35, 20, 5]],
    "about a slanted plane": [[-20, -15, 0, 0, -5, 5], [5, 0, 0, 15, 20, 5]],
    "across the plane": [[-7, 0, 0, 3, 20, 5], [-3, 0, 0, 7, 20, 5]],
    "only the image": [[-15, 0, 0, -5, 20, 5]],
    "cut with the body and its image": 22000.0,
    "names of the image": [
        "F2:inst1(F1:bottom)",
        "F2:inst1(F1:side0)",
        "F2:inst1(F1:side1)",
        "F2:inst1(F1:side2)",
        "F2:inst1(F1:side3)",
        "F2:inst1(F1:top)",
    ],
}


def observe():
    return {
        "about YZ": _boxes(5, "yz"),
        "about a plane at x=20": _boxes(5, _plane([20, 0, 0], [1, 0, 0])),
        "about a slanted plane": _boxes(5, _plane([0, 0, 0], [1, 1, 0])),
        "across the plane": _boxes(-3, "yz"),
        "only the image": _only_image(),
        "cut with the body and its image": _cut(),
        "names of the image": _names(),
    }


def _plane(origin, normal):
    return {"origin": origin, "normal": normal}


def _commands(x, plane, number=1):
    corner = Frame().moved((x + 5.0, 10.0, 2.5))
    body = {**shape(ir.Box(10, 20, 5), corner), "operation": "new_body"}
    objects = {"type": "bodies", "bodies": [f"F{number}.b0"]}
    mirror = {"type": "mirror", "objects": objects, "plane": plane, "combine": False}
    return [
        _add(f"F{number}", {**body, "participants": []}),
        _add(f"F{number + 1}", mirror),
    ]


def _add(uid, definition):
    return Command("add_feature", {"uid": uid, "def": definition})


def _boxes(x, plane, *after):
    with MitCad() as cad:
        cad.send([*_commands(x, plane), *after])
        return sorted(
            [round(place) for place in (*one.minimum, *one.maximum)]
            for one in cad.measure()
        )


def _only_image():
    remove = {"type": "remove_body", "bodies": ["F1.b0"]}
    return _boxes(5, "yz", _add("F3", remove))


def _cut():
    """Cut a plate of 60 x 40 x 10 with a block of 10 x 20 x 5 and its image."""
    plate = {**shape(ir.Box(60, 40, 10), Frame().moved((0.0, 10.0, 5.0)))}
    plate |= {"operation": "new_body", "participants": []}
    combine = {
        "type": "combine",
        "target": "F1.b0",
        "tools": ["F2.b0", "F3.b0"],
        "operation": "cut",
        "keep_tools": False,
        "new_component": False,
    }
    with MitCad() as cad:
        cad.send([_add("F1", plate), *_commands(5, "yz", 2), _add("F4", combine)])
        return round(sum(one.volume for one in cad.measure()), 3)


def _names():
    with MitCad() as cad:
        cad.send(_commands(5, "yz"))
        faces = cad.design.query("faces", body="F2.b0")
        return sorted(name for one in faces for name in one["names"])
