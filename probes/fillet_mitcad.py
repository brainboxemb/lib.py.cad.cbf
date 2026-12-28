"""Round edges in MitCAD that a second fillet or a large radius makes difficult.

---
id: PROBE-FILLET-02
question: What does a fillet do with a smooth chain and with a radius that is too large?
program: mitcad
version: 0.86.0
conclusion: >-
  It always follows a smooth chain, and it can list those chains beforehand. An edge
  keeps its name after another fillet. A radius that is too large is refused.
---
"""

from cbf import Box
from cbf.backends import Command, MitCad
from cbf.errors import BackendError

EXPECTED = {
    "volume after rounding the top": 23959.577,
    "radius that is too large": "refused",
    "edges in the chain at the top": 3,
}


def observe():
    return {
        "volume after rounding the top": _round_top_after_corner(radius=1),
        "radius that is too large": _round_top_after_corner(radius=50),
        "edges in the chain at the top": _chain_after_corner(),
    }


def _round_top_after_corner(radius):
    """Round an upright corner of a plate and then one edge of the top."""
    with MitCad() as cad:
        cad.send(cad.translate(Box(60, 40, 10).node))
        cad.send([_fillet("F2", "E{F1:side1|F1:side2}", 3)])
        try:
            cad.send([_fillet("F3", "E{F1:side1|F1:top}", radius)])
        except BackendError:
            return "refused"
        return round(cad.measure()[0].volume, 3)


def _chain_after_corner():
    with MitCad() as cad:
        cad.send(cad.translate(Box(60, 40, 10).node))
        cad.send([_fillet("F2", "E{F1:side1|F1:side2}", 3)])
        chains = cad.query({"query": "tangent_chains", "body": "F1.b0"})["chains"]
        return next(len(chain) for chain in chains if "E{F1:side1|F1:top}" in chain)


def _fillet(uid, edge, radius):
    definition = {"type": "fillet", "body": "F1.b0", "edges": [edge], "radius": radius}
    return Command("add_feature", {"uid": uid, "def": definition})
