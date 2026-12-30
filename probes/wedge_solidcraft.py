"""Make a box with another size at one end in SolidCraft.

---
id: PROBE-WEDGE-01
question: Can a wedge be a tapered box, and can we tell its faces apart?
program: solidcraft
version: 0.77.0
conclusion: >-
  Yes. It narrows or widens along Y, in two directions at once, and has no option to
  turn it. Its faces only have numbers. The first four are always the same sides, but
  which of the last two is the narrow end depends on the sizes. The direction of a face
  tells it, and the numbers stay the same when the wedge moves.
---
"""

import solidcraft

EXPECTED = {
    "volume, 60 x 40 to 40 x 20": 30666.667,
    "volume, 60 x 40 to 80 x 50": 63333.333,
    "volume, 60 x 40 to 60 x 40": 48000.0,
    "narrow end, 60 x 40 to 40 x 20": "F1:face:5",
    "narrow end, 60 x 40 to 40 x 40": "F1:face:4",
    "narrow end after a move": "F1:face:5",
    "wide end, in both": ["F1:face:3", "F1:face:3"],
}


def observe():
    return {
        "volume, 60 x 40 to 40 x 20": _wedge(40, 20, _volume),
        "volume, 60 x 40 to 80 x 50": _wedge(80, 50, _volume),
        "volume, 60 x 40 to 60 x 40": _wedge(60, 40, _volume),
        "narrow end, 60 x 40 to 40 x 20": _wedge(40, 20, _end(1)),
        "narrow end, 60 x 40 to 40 x 40": _wedge(40, 40, _end(1)),
        "narrow end after a move": _wedge(40, 20, _end(1), moved=[5, 6, 7]),
        "wide end, in both": [_wedge(40, width, _end(-1)) for width in (20, 40)],
    }


def _volume(design):
    return round(design.measure()["bodies"][0]["volume_mm3"], 3)


def _end(direction):
    """Look for the face that is square to Y, on one side."""

    def read(design):
        faces = design.body_topology(body="Wedge")["faces"]
        return next(
            face["name"]
            for face in faces
            if face["plane_normal"][1] * direction > 1 - 1e-9
        )

    return read


def _wedge(length, width, read, moved=None):
    """Stand on 60 x 40, which is X and Z here, and be 20 high along Y."""
    with solidcraft.headless() as design:
        solid = design.cmd.solid
        solid.wedge(
            length=60,
            width=20,
            height=40,
            top_x_min=30 - length / 2,
            top_x_max=30 + length / 2,
            top_z_min=20 - width / 2,
            top_z_max=20 + width / 2,
            body_name="Wedge",
        )
        if moved:
            solid.move(bodies=["Wedge"], translate=moved)
        return read(design)
