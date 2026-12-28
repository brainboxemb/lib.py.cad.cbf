"""A plate with two holes."""

from cbf import Box, Cylinder

plate = Box(60, 40, 10)
hole = Cylinder(d=8, h=20)

model = plate - hole - hole.copy().move(x=15)
