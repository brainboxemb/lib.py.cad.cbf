"""A pin that turns in a plate, both corrected for the printer.

---
api:
  - API-BOX
  - API-COMPENSATION
  - API-COMPONENT
  - API-COMPONENT-CLASS
  - API-CUT
  - API-CYLINDER
  - API-GROW
  - API-SHRINK
"""

from cbf import Box, Compensation, Component, Cylinder, component, grow, shrink


@component
class Pin:
    """A round pin, which the printer makes too thick."""

    diameter = 10

    def build(self):
        return Cylinder(d=shrink(self.diameter, self.compensation), h=20)


@component
class Plate:
    """A plate around the pin, with a hole that the printer makes too small."""

    diameter = 10
    clearance = 0.2  # the room of the design, also with a perfect printer

    def build(self):
        hole = self.diameter + 2 * self.clearance
        return Box(30, 30, 5) - Cylinder(d=grow(hole, self.compensation), h=6)


# Measured on a test piece of this printer and material.
PRINT = Compensation(0.1)
PrintedPin = component(Pin, compensation=PRINT)
PrintedPlate = component(Plate, compensation=PRINT)

with Component("Hinge") as model:
    PrintedPin()  # 9.8 in the model, and 10 after printing
    PrintedPlate()  # a hole of 10.6 in the model, and 10.4 after printing
