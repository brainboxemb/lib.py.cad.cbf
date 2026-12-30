"""Keep one side of a body with the split command of SolidCraft.

---
id: PROBE-SPLIT-03
question: Can the split command keep one side of any body and any plane?
program: solidcraft
version: 0.77.0
conclusion: >-
  Not always. It works for a side that is one piece. It refuses a side of two pieces,
  and a plane that misses the body. Without a side it gives
  all pieces, and the largest one keeps the name of the body.
---
"""

import solidcraft

BAR, SLOT = (60, 30, 10), (40, 10, 20)  # The slot is open at +X: two legs there.
LEG = 30 * 10 * 10
EXPECTED = {
    "negative side": 9000,
    "positive side, two legs": "refused",
    "plane that misses": "refused",
    "all pieces": {"Bar": 9000, "Bar (1)": LEG, "Bar (2)": LEG},
}


def observe():
    return {
        "negative side": _volume(x=0, side=False),
        "positive side, two legs": _volume(x=0, side=True),
        "plane that misses": _volume(x=100, side=False),
        "all pieces": _pieces(),
    }


def _pieces():
    """Split without choosing a side."""
    with solidcraft.headless() as design:
        _add_bar(design.cmd.solid)
        plane = {"origin": [0, 0, 0], "normal": [1, 0, 0]}
        design.cmd.solid.split_body(body="Bar", plane=plane)
        bodies = design.measure()["bodies"]
        return {body["name"]: round(body["volume_mm3"], 6) for body in bodies}


def _add_bar(solid):
    for name, size, middle in (("Bar", BAR, 0), ("Slot", SLOT, 20)):
        length, width, height = size
        solid.box(
            length=length,
            width=width,
            height=height,
            corner=[middle - length / 2, -width / 2, -height / 2],
            operation="new",
            body_name=name,
        )
    solid.combine(operation="cut", target="Bar", tools=["Slot"])


def _volume(x, side):
    with solidcraft.headless() as design:
        solid = design.cmd.solid
        _add_bar(solid)
        plane = {"origin": [x, 0, 0], "normal": [1, 0, 0]}
        try:
            solid.split_body(
                body="Bar", trim_planes=[plane], trim_piece={"sides": [side]}
            )
        except Exception:
            return "refused"
        return round(design.measure()["total"]["volume_mm3"], 6)
