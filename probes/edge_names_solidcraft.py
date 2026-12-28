"""See what happens to edge names in SolidCraft when a model changes.

---
id: PROBE-EDGE-01
question: Does an edge name keep pointing at the same edge?
program: solidcraft
version: 0.75.0
conclusion: >-
  After a size change it does. After swapping two holes it does not: the names
  stay the same, but the name of one hole now points at the other hole. A name
  holds the number of the feature, not its meaning.
---
"""

import solidcraft

RIM = "F1:+z|F2:side"
EXPECTED = {
    "names after a size change": "same",
    "names after swapping the holes": "same",
    "hole found first": "right",
    "hole found after a size change": "right",
    "hole found after swapping": "left",
}


def observe():
    first = _edges(length=60, holes=[(10, 8), (-10, 6)])
    longer = _edges(length=80, holes=[(10, 8), (-10, 6)])
    swapped = _edges(length=60, holes=[(-10, 6), (10, 8)])
    return {
        "names after a size change": _compare(first, longer),
        "names after swapping the holes": _compare(first, swapped),
        "hole found first": _side(first),
        "hole found after a size change": _side(longer),
        "hole found after swapping": _side(swapped),
    }


def _edges(length, holes):
    with solidcraft.headless() as design:
        solid = design.cmd.solid
        corner = [-length / 2, -20, -5]
        solid.box(length=length, width=40, height=10, corner=corner, body_name="Plate")
        for x, diameter in holes:
            solid.cylinder(
                diameter=diameter,
                height=20,
                base=[x, 0, -10],
                operation="cut",
                targets=["Plate"],
            )
        edges = design.body_topology(body="Plate")["edges"]
        return {edge["name"]: edge["mid"] for edge in edges}


def _compare(first, second):
    return "same" if set(first) == set(second) else "different"


def _side(edges):
    return "right" if edges[RIM][0] > 0 else "left"
