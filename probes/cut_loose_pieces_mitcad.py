"""Cut a body of two loose bars in MitCAD.

---
id: PROBE-PIECES-02
question: Does a cut make separate bodies of pieces that were already loose?
program: mitcad
version: 0.98.0
conclusion: >-
  Always. Every loose piece becomes a body, also when the cut splits nothing.
---
"""

from cbf import Box
from cbf.backends import MitCad

BAR = Box(20, 10, 10)
BARS = BAR.copy().move(x=-20) + BAR.copy().move(x=20)
SLOT = Box(2, 30, 30)
EXPECTED = {"slot in one bar": 3, "slot that misses": 2}


def observe():
    return {
        "slot in one bar": _bodies(BARS - SLOT.copy().move(x=20)),
        "slot that misses": _bodies(BARS - SLOT),
    }


def _bodies(model):
    with MitCad() as cad:
        cad.send(cad.translate(model.node))
        return len(cad.measure())
