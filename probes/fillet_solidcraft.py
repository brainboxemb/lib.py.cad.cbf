"""Round edges in SolidCraft that a second fillet or a large radius makes difficult.

---
id: PROBE-FILLET-01
question: What does a fillet do with a smooth chain and with a radius that is too large?
program: solidcraft
version: 0.76.0
conclusion: >-
  It can follow a smooth chain or round only the picked edge. An edge keeps its name
  after another fillet. A radius that is too large is refused.
---
"""

import solidcraft

EXPECTED = {
    "volume with the chain": 23959.577,
    "volume without the chain": 23972.527,
    "radius that is too large": "refused",
}


def observe():
    return {
        "volume with the chain": _round_top_after_corner(radius=1, tangent_chain=True),
        "volume without the chain": _round_top_after_corner(
            radius=1, tangent_chain=False
        ),
        "radius that is too large": _round_top_after_corner(
            radius=50, tangent_chain=True
        ),
    }


def _round_top_after_corner(**options):
    """Round an upright corner of a plate and then one edge of the top."""
    with solidcraft.headless() as design:
        solid = design.cmd.solid
        corner = [-30, -20, -5]
        solid.box(length=60, width=40, height=10, corner=corner, body_name="Plate")
        solid.fillet(edges=[_edge(design, "F1:+x|F1:+y")], radius=3)
        try:
            solid.fillet(edges=[_edge(design, "F1:+x|F1:+z")], **options)
        except solidcraft.SolidCraftError:
            return "refused"
        return round(design.measure()["bodies"][0]["volume_mm3"], 3)


def _edge(design, name):
    edges = design.body_topology(body="Plate")["edges"]
    index = next(edge["index"] for edge in edges if edge["name"] == name)
    return {"body": "Plate", "index": index}
