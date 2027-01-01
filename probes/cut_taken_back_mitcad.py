"""Take a cut back in MitCAD, and use its shape as a body.

---
id: PROBE-CUT-04
question: Can a shape that split a body be made again as a body, for one combine?
program: mitcad
version: 0.98.0
conclusion: >-
  After undo, yes. After delete_feature the new feature cannot have the same id: the
  pieces of the cut are remembered under it, and the combine fails.
---
"""

from cbf import ir
from cbf.backends import Command, MitCad
from cbf.backends.mitcad.shapes import shape
from cbf.errors import BackendError
from cbf.ir import Frame

EXPECTED = {
    "undo": {"bodies": 2, "volume": 4000.0},
    "delete_feature": "a body is a piece",
}


def observe():
    return {
        "undo": _again(Command("undo", {})),
        "delete_feature": _again(Command("delete_feature", {"uid": "F2"})),
    }


def _again(back):
    """Cut a bar in two, take that back, and do it again with a combine."""
    bar = shape(ir.Box(60, 10, 10), Frame())
    gap = shape(ir.Box(20, 20, 20), Frame())
    bodies = {"type": "combine", "target": "F1.b0", "tools": ["F2.b0"]}
    how = {"operation": "cut", "keep_tools": False, "new_component": False}
    new = {"operation": "new_body", "participants": []}
    with MitCad() as cad:
        _add(cad, "F1", {**bar, **new})
        _add(cad, "F2", {**gap, "operation": "cut", "participants": ["F1.b0"]})
        cad.design.run(back)
        _add(cad, "F2", {**gap, **new})
        try:
            _add(cad, "F3", {**bodies, **how})
        except BackendError as error:
            reason = EXPECTED["delete_feature"]
            return reason if reason in str(error) else str(error)
        solids = cad.measure()
        volume = round(sum(one.volume for one in solids), 3)
        return {"bodies": len(solids), "volume": volume}


def _add(cad, uid, definition):
    cad.design.run(Command("add_feature", {"uid": uid, "def": definition}))
