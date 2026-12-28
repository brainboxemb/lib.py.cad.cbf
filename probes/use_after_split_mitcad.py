"""Go on with a shape that a cut split in two, in MitCAD.

---
id: PROBE-SPLIT-02
question: Does the next operation work on both pieces, and does joining them help?
program: mitcad
version: 0.86.0
conclusion: >-
  No. The program gives no error, but the operation uses only the piece that kept the
  name; the other piece stays as it was. After a join of both pieces to one body,
  every operation gives the right volume.
---
"""

from cbf.backends import Command, MitCad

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
    boxes = [_box(f"F{n}", size) for n, size in enumerate((BAR, GAP, NEXT), 1)]
    with MitCad() as cad:
        cad.send([*boxes, _combine("F4", "cut", "F2.b0")])
        if joined:
            cad.send([_combine("F5", "join", "F4.b0", one_body=True)])
        cad.send([_combine("F6", operation, "F3.b0")])
        return round(sum(solid.volume for solid in cad.measure()), 6)


def _combine(uid, operation, tool, **options):
    definition = {
        "type": "combine",
        "target": "F1.b0",
        "tools": [tool],
        "operation": operation,
        "keep_tools": False,
        "new_component": False,
        **options,
    }
    return Command("add_feature", {"uid": uid, "def": definition})


def _box(uid, size):
    length, width, height = size
    plane = {"origin": [0, 0, -height / 2], "normal": [0, 0, 1], "x_axis": [1, 0, 0]}
    definition = {
        "type": "box",
        "plane": plane,
        "corner": [-length / 2, -width / 2],
        "length": length,
        "width": width,
        "height": height,
        "symmetric": False,
        "operation": "new_body",
        "participants": [],
    }
    return Command("add_feature", {"uid": uid, "def": definition})
