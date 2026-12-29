"""Change the unit of a design after it was built, in MitCAD.

---
id: PROBE-UNITS-02
question: Does a design keep its size when it gets another unit afterwards?
program: mitcad
version: 0.98.0
conclusion: >-
  Yes. The volume stays the same. A size that is sent to a design in inches is still
  read as millimeters.
---
"""

from cbf import Box
from cbf.backends import Command, MitCad

BOX = Box(10, 10, 10).node
EXPECTED = {"volume": 1000.0, "unit": "in", "volume of a box made after it": 1000.0}


def observe():
    with MitCad() as backend:
        backend.send(backend.translate(BOX))
        backend.design.run(Command("set_units", {"length": "in"}))
        first = backend.measure()[0].volume
        unit = backend.design.query("document")["units"]["length"]
        backend.clear()
        backend.design.run(Command("set_units", {"length": "in"}))
        backend.send(backend.translate(BOX))
        second = backend.measure()[0].volume
    return {
        "volume": round(first, 6),
        "unit": unit,
        "volume of a box made after it": round(second, 6),
    }
