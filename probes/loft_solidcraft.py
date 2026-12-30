"""Go from one sketch to another in SolidCraft.

---
id: PROBE-LOFT-01
question: What solid does SolidCraft make between sketches, and how is each face called?
program: solidcraft
version: 0.77.0
conclusion: >-
  One command does it. Between two rectangles or two circles the volume is as
  calculated. Two sketches in one plane are refused, and so are two loose shapes on each
  sketch. With a third sketch it makes a smooth wall through all of them. The ends are
  called start and end, and a wall has the name of the curve on the first sketch.
---
"""

import solidcraft

EXPECTED = {
    "square 40 to square 20": 28000.0,
    "circle 40 to circle 20": 21991.149,
    "square 40 to circle 20": 26310.544,
    "circles of 40, 20 and 30, 10 and 30 apart": 15710.6,
    "both in one plane": "refused",
    "two circles on each": "refused",
    "faces": ["F3:end", "F3:side:c", "F3:start"],
}


def observe():
    circles = [(0, _circles(40)), (10, _circles(20)), (40, _circles(30))]
    pair = _circles(10, -15, 15)
    return {
        "square 40 to square 20": _loft((0, _square(40)), (30, _square(20))),
        "circle 40 to circle 20": _loft((0, _circles(40)), (30, _circles(20))),
        "square 40 to circle 20": _loft((0, _square(40)), (30, _circles(20))),
        "circles of 40, 20 and 30, 10 and 30 apart": _loft(*circles, digits=1),
        "both in one plane": _loft((0, _square(40)), (0, _square(20))),
        "two circles on each": _loft((0, pair), (30, pair)),
        "faces": _loft((0, _circles(40)), (30, _circles(20)), read=_faces),
    }


def _square(size):
    half = size / 2

    def draw(sketch):
        sketch.rectangle.two_point(p0=[-half, -half], p1=[half, half])

    return draw


def _circles(diameter, *places):
    def draw(sketch):
        for x in places or (0,):
            sketch.circle.center(center=[x, 0], diameter=diameter)

    return draw


def _volume(design, digits):
    return round(design.measure()["bodies"][0]["volume_mm3"], digits)


def _faces(design, digits):
    faces = design.body_topology(body="Loft")["faces"]
    return sorted(face["name"].rstrip("0123456789") for face in faces)


def _loft(*drawings, digits=3, read=_volume):
    with solidcraft.headless() as design:
        commands = design.cmd
        for number, (height, draw) in enumerate(drawings):
            axes = {"x_dir": [1, 0, 0], "y_dir": [0, 1, 0]}
            plane = {"origin": [0, 0, height], **axes}
            commands.sketch.create(plane=plane, name=f"Drawing{number}")
            draw(commands.sketch)
            commands.sketch.finish()
        sections = [{"sketch": f"Drawing{number}"} for number in range(len(drawings))]
        try:
            commands.solid.loft(sections=sections, body_name="Loft")
        except Exception:
            return "refused"
        return read(design, digits)
