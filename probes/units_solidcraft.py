"""Change the unit of a design after it was built, in SolidCraft.

---
id: PROBE-UNITS-01
question: Does a design keep its size when it gets another unit afterwards?
program: solidcraft
version: 0.76.0
conclusion: >-
  Yes. The volume stays the same, and a new design is in millimeters again.
---
"""

import solidcraft

CUBE = {"length": 10, "width": 10, "height": 10}
EXPECTED = {"volume": 1000.0, "unit": "in", "unit of the next design": "mm"}


def observe():
    with solidcraft.headless() as session:
        session.call_command(id="solid.box", params=CUBE)
        session.call_command(id="document.units", params={"units": "in"})
        volume = session.measure()["total"]["volume_mm3"]
        unit = session.call_command(id="document.inspect", params={})["units"]
        session.call_command(id="file.new", params={})
        after = session.call_command(id="document.inspect", params={})["units"]
    return {
        "volume": round(volume, 6),
        "unit": unit,
        "unit of the next design": after,
    }
