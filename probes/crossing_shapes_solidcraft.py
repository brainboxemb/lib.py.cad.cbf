"""Extrude shapes that cross in one sketch, in SolidCraft.

---
id: PROBE-SKETCH-03
question: What does an extrude make of shapes in one sketch that cross or are apart?
program: solidcraft
version: 0.76.0
conclusion: >-
  One body. Shapes that cross become one solid without walls inside. Shapes that are
  apart stay one body with the setting one_body.
---
"""

import math

import solidcraft

EXPECTED = {
    "crossing": {"bodies": 1, "area": 2557.079633, "walls": 6},
    "apart": {"bodies": 1, "area": 100.530965, "walls": 2},
}


def observe():
    return {
        "crossing": _extrude(_rectangle, lambda design: _circle(design, 30, 20)),
        "apart": _extrude(
            lambda design: _circle(design, -15, 8),
            lambda design: _circle(design, 15, 8),
        ),
    }


def _rectangle(design):
    corners = [[-30, -20], [30, -20], [30, 20], [-30, 20]]
    design.call_command(id="sketch.line", params={"points": corners, "closed": True})


def _circle(design, x, diameter):
    circle = {"center": [x, 0], "diameter": diameter}
    design.call_command(id="sketch.circle.center", params=circle)


def _extrude(*shapes):
    with solidcraft.headless() as design:
        design.cmd.sketch.create(plane="XY")
        for draw in shapes:
            draw(design)
        design.cmd.sketch.finish()
        params = {"distance": 1, "profiles": "all", "touching": "one_body"}
        made = design.call_command(id="solid.extrude", params=params)
        faces = design.body_topology(body=made["created_bodies"][0])["faces"]
        volume = math.fsum(body["volume_mm3"] for body in design.measure()["bodies"])
        return {
            "bodies": len(made["created_bodies"]),
            "area": round(volume, 6),
            "walls": sum(face["name"].startswith("F2:side") for face in faces),
        }
