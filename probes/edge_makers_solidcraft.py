"""Ask SolidCraft which shape made the faces next to an edge.

---
id: PROBE-EDGE-02
question: Does an edge still tell which shapes made its faces after they are combined?
program: solidcraft
version: 0.77.0
conclusion: >-
  Yes. A face keeps the number of the shape that made it, also after a cut, and when a
  slot splits it. Only two flush faces that become one keep one of the two names.
---
"""

import solidcraft

EXPECTED = {
    "rim of a hole": ["F1:+z|F2:side"],
    "foot of a boss": ["F1:+z|F2:side"],
    "sides of a slot at the top": [
        "F1:+z#[F1:+x,F2:+x]|F2:+x",
        "F1:+z#[F1:-x,F2:-x]|F2:-x",
    ],
    "top of two flush boxes": ["F1:+z"],
}


def observe():
    return {
        "rim of a hole": _shared_edges(
            "cylinder", "cut", diameter=8, base=[10, 0, -20]
        ),
        "foot of a boss": _shared_edges(
            "cylinder", "join", diameter=8, base=[10, 0, 5]
        ),
        "sides of a slot at the top": _shared_edges(
            "box", "cut", length=4, width=60, corner=[-2, -30, 2]
        ),
        "top of two flush boxes": _top_of_flush_boxes(),
    }


def _shared_edges(shape, operation, **size):
    """Return the edges at the top of the plate that the second shape made."""
    edges = _combine(shape, operation, height=40, **size)["edges"]
    names = [edge["name"] for edge in edges]
    return sorted(name for name in names if "F1:+z" in name and "|F2:" in name)


def _top_of_flush_boxes():
    size = {"length": 20, "width": 40, "height": 10, "corner": [30, -20, -5]}
    faces = _combine("box", "join", **size)["faces"]
    return [face["name"] for face in faces if face["plane_normal"] == [0.0, 0.0, 1.0]]


def _combine(shape, operation, **size):
    with solidcraft.headless() as design:
        solid = design.cmd.solid
        corner = [-30, -20, -5]
        solid.box(length=60, width=40, height=10, corner=corner, body_name="Plate")
        getattr(solid, shape)(operation=operation, targets=["Plate"], **size)
        return design.body_topology(body="Plate")
