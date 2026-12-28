"""Keep one side of a body with the split command of MitCAD.

---
id: PROBE-SPLIT-04
question: Can the split command keep one side of any body and any plane?
program: mitcad
version: 0.86.0
conclusion: >-
  Not always. It works for a side of one or more pieces. It refuses a plane that misses
  the body, also for the side that has all the material.
---
"""

from cbf import Box
from cbf.backends import Command, MitCad
from cbf.errors import BackendError

BAR, SLOT = (60, 30, 10), (40, 10, 20)  # The slot is open at +X: two legs there.
LEG = 30 * 10 * 10
EXPECTED = {
    "negative side": 9000,
    "positive side, two legs": 2 * LEG,
    "plane that misses": "refused",
}


def observe():
    return {
        "negative side": _volume(x=0, side="back"),
        "positive side, two legs": _volume(x=0, side="front"),
        "plane that misses": _volume(x=100, side="back"),
    }


def _volume(x, side):
    bar = Box(*BAR) - Box(*SLOT).move(x=20)
    split = {
        "type": "split_body",
        "bodies": ["F1.b0"],
        "tool": {"origin": [x, 0, 0], "normal": [1, 0, 0]},
        "keep": [{"side": side}],
    }
    with MitCad() as cad:
        cad.send(cad.translate(bar.node))
        try:
            cad.send([Command("add_feature", {"uid": "F9", "def": split})])
        except BackendError:
            return "refused"
        return round(sum(solid.volume for solid in cad.measure()), 6)
