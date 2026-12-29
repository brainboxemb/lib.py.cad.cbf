"""Go on with a shape that a cut split in two, in SolidCraft.

---
id: PROBE-SPLIT-01
question: Does the next operation work on both pieces, and does joining them help?
program: solidcraft
version: 0.77.0
conclusion: >-
  No. The program gives no error, but the operation uses only the piece that kept the
  name; the other piece stays as it was. After a join of both pieces to one body,
  every operation gives the right volume.
---
"""

import solidcraft

BAR, GAP, NEXT = (60, 10, 10), (20, 20, 20), (50, 4, 20)
PIECE = 20 * 10 * 10
SHARED = 15 * 4 * 10  # What each piece shares with NEXT.
RIGHT = {
    "join": 2 * PIECE + 50 * 4 * 20 - 2 * SHARED,
    "cut": 2 * PIECE - 2 * SHARED,
    "intersect": 2 * SHARED,
}
EXPECTED = {
    "join": PIECE + 50 * 4 * 20 - SHARED + PIECE,
    "cut": PIECE - SHARED + PIECE,
    "intersect": SHARED + PIECE,
    **{f"{operation} after joining": volume for operation, volume in RIGHT.items()},
}


def observe():
    return {
        name: _volume(name.split()[0], joined=name not in RIGHT) for name in EXPECTED
    }


def _volume(operation, joined):
    with solidcraft.headless() as design:
        solid = design.cmd.solid
        for name, size in {"Bar": BAR, "Gap": GAP, "Next": NEXT}.items():
            length, width, height = size
            solid.box(
                length=length,
                width=width,
                height=height,
                corner=[-side / 2 for side in size],
                operation="new",
                body_name=name,
            )
        cut = design.call_command(
            id="solid.combine",
            params={"operation": "cut", "target": "Bar", "tools": ["Gap"]},
        )
        if joined:
            pieces = cut["created_bodies"]
            solid.combine(
                operation="join", target="Bar", tools=pieces, touching="one_body"
            )
        solid.combine(operation=operation, target="Bar", tools=["Next"])
        return round(design.measure()["total"]["volume_mm3"], 6)
