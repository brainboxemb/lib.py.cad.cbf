"""Join and intersect shapes that are apart in SolidCraft.

---
id: PROBE-COMBINE-01
question: How many bodies does a combine give, and how does it read several tools?
program: solidcraft
version: 0.76.0
conclusion: >-
  A join with touching=one_body always gives one body. An intersection keeps what
  the target shares with any of the tools, not with all of them, and can fall apart.
---
"""

import solidcraft

EXPECTED = {
    "join apart": [2000.0],
    "join on an edge": [2000.0],
    "join on an edge without one_body": [1000.0, 1000.0],
    "intersect with two tools": [800.0],
    "intersect with two tools apart": [250.0, 250.0],
}


def observe():
    return {
        "join apart": _volumes((50, 0), operation="join", touching="one_body"),
        "join on an edge": _volumes((10, 10), operation="join", touching="one_body"),
        "join on an edge without one_body": _volumes((10, 10), operation="join"),
        "intersect with two tools": _volumes((5, 0), (2, 0), operation="intersect"),
        "intersect with two tools apart": _volumes(
            (7.5, 0), (-7.5, 0), operation="intersect"
        ),
    }


def _volumes(*places, **options):
    """Combine a cube of 10 mm with equal cubes at other places."""
    with solidcraft.headless() as design:
        solid = design.cmd.solid
        names = [f"Cube{number}" for number in range(len(places) + 1)]
        for name, (x, y) in zip(names, [(0, 0), *places], strict=True):
            solid.box(
                length=10,
                width=10,
                height=10,
                corner=[x, y, 0],
                operation="new",
                body_name=name,
            )
        solid.combine(target=names[0], tools=names[1:], keep_tools=False, **options)
        bodies = design.measure()["bodies"]
        return [round(body["volume_mm3"], 6) for body in bodies]
