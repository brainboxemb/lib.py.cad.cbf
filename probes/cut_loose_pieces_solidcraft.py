"""Cut a body of two loose bars in SolidCraft.

---
id: PROBE-PIECES-01
question: Does a cut make separate bodies of pieces that were already loose?
program: solidcraft
version: 0.77.0
conclusion: >-
  Only when the cut splits something. Then every loose piece becomes a body; otherwise
  the bars stay one body.
---
"""

from cbf import Box
from cbf.backends import SolidCraft

BAR = Box(20, 10, 10)
BARS = BAR.copy().move(x=-20) + BAR.copy().move(x=20)
SLOT = Box(2, 30, 30)
EXPECTED = {"slot in one bar": 3, "slot that misses": 1}


def observe():
    return {
        "slot in one bar": _bodies(BARS - SLOT.copy().move(x=20)),
        "slot that misses": _bodies(BARS - SLOT),
    }


def _bodies(model):
    with SolidCraft() as cad:
        cad.send(cad.translate(model.node))
        return len(cad.measure())
