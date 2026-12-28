"""A cube with a bore along every axis."""

from cbf import Axis, Box, Cylinder

size = 50
diameter = 20

model = (
    Box(size, size, size)
    - Cylinder(d=diameter, h=size, axis=Axis.X)
    - Cylinder(d=diameter, h=size, axis=Axis.Y)
    - Cylinder(d=diameter, h=size, axis=Axis.Z)
)
