"""Scale a body in MitCAD.

---
id: PROBE-SCALE-02
question: What does MitCAD scale, along which axes, and does a face keep its name?
program: mitcad
version: 0.98.0
conclusion: >-
  One feature does it, about any point, with one factor or one for each axis. The axes
  are those of the model, so a box that was turned gets slanted. A face keeps its name.
  A factor of 0 or less is refused.
---
"""

from cbf import Box
from cbf.backends import Command, MitCad
from cbf.errors import BackendError

BLOCK = Box(20, 10, 4)
NAMES = ["F1:bottom", "F1:side0", "F1:side1", "F1:side2", "F1:side3", "F1:top"]
EXPECTED = {
    "factor 2 about the origin": (6400.0, [40.0, 80.0]),
    "factor 2 about its middle": (6400.0, [10.0, 50.0]),
    "a factor for each axis": (800.0, [40.0, 80.0]),
    "turned by 30 degrees, x 2": (1600.0, [-22.321, 22.321]),
    "factor 0": "refused",
    "factor -1": "refused",
    "names after it": NAMES,
}


def observe():
    there, turned = BLOCK.copy().at(x=30), BLOCK.copy().rotate(z=30)
    return {
        "factor 2 about the origin": _scale(there, _uniform(2)),
        "factor 2 about its middle": _scale(there, _uniform(2), about=30),
        "a factor for each axis": _scale(there, _by_axis(2, 0.5, 1)),
        "turned by 30 degrees, x 2": _scale(turned, _by_axis(2, 1, 1)),
        "factor 0": _scale(there, _uniform(0)),
        "factor -1": _scale(there, _uniform(-1)),
        "names after it": _scale(there, _by_axis(2, 0.5, 1), read=_names),
    }


def _uniform(factor):
    return {"type": "uniform", "factor": factor}


def _by_axis(x, y, z):
    return {"type": "non_uniform", "x": x, "y": y, "z": z}


def _size(cad):
    (solid,) = cad.measure()
    along_x = [round(end[0], 3) for end in (solid.minimum, solid.maximum)]
    return round(solid.volume, 3), along_x


def _names(cad):
    faces = cad.design.query("faces", body="F1.b0")
    return sorted(face["names"][0] for face in faces)


def _scale(solid, scale, about=0, read=_size):
    with MitCad() as cad:
        cad.send(cad.translate(solid.node))
        definition = {
            "type": "scale",
            "bodies": ["F1.b0"],
            "point": {"point": [about, 0, 0]},
            "scale": scale,
        }
        try:
            cad.design.run(Command("add_feature", {"uid": "F9", "def": definition}))
        except BackendError:
            return "refused"
        return read(cad)
