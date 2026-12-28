Feature: Put at a position

  @PLACE-03
  Rule: at puts the origin of a solid at a position, wherever the solid was

    Scenario: A positioned hole is created in its final position
      Given the model Box(60, 40, 10) - Cylinder(d=8, h=20).move(x=5).at(x=15, y=3)
      Then SolidCraft uses solid.box, solid.cylinder
      And MitCAD uses box, cylinder, combine

    @cad
    Scenario: Earlier moves do not count and missing coordinates are zero
      Given the model Box(10, 10, 10).move(x=50, y=50).at(x=5)
      Then every backend measures 1 solid
      And it lies between [0, -5, -5] and [10, 5, 5]

    @cad
    Scenario: Keep the rotation
      Given the model Box(20, 10, 6).rotate(z=90).at(x=5, z=3)
      Then every backend measures 1 solid
      And it lies between [0, -10, 0] and [10, 10, 6]

    @cad
    Scenario: A cut solid keeps the origin of its first solid
      Given the model (Box(20, 20, 10).move(x=50) - Box(10, 20, 10).move(x=55)).at(x=10)
      Then every backend measures 1 solid
      And it lies between [0, -10, -5] and [10, 10, 5]
