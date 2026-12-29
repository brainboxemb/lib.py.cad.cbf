Feature: Put at a position

  @PLACE-03
  Rule: at puts the origin of a solid at a position, wherever the solid was

    Scenario: A positioned hole is created in its final position
      # ---
      # description: Checks that at adds no move to the design in either program.
      # ---
      Given the model Box(60, 40, 10) - Cylinder(d=8, h=20).move(x=5).at(x=15, y=3)
      Then SolidCraft uses solid.box, solid.cylinder
      And MitCAD uses box, cylinder, combine

    @cad
    Scenario: Earlier moves do not count and missing coordinates are zero
      # ---
      # description: >-
      #   Checks that at gives the place itself and adds nothing to the place where the box was.
      #   Without y the box goes back to y=0.
      # ---
      Given the model Box(10, 10, 10).move(x=50, y=50).at(x=5)
      Then every backend measures 1 solid
      And it lies between [0, -5, -5] and [10, 5, 5]

    @cad
    Scenario: Keep the rotation
      # ---
      # description: >-
      #   Checks that at changes only the place of a turned box, and does not turn it back.
      # ---
      Given the model Box(20, 10, 6).rotate(z=90).at(x=5, z=3)
      Then every backend measures 1 solid
      And it lies between [0, -10, 0] and [10, 10, 6]

    @cad
    Scenario: A cut solid keeps the origin of its first solid
      # ---
      # description: >-
      #   Checks that at places a cut box by the origin of the box, and not by the middle of what
      #   is left or by the tool.
      # ---
      Given the model (Box(20, 20, 10).move(x=50) - Box(10, 20, 10).move(x=55)).at(x=10)
      Then every backend measures 1 solid
      And it lies between [0, -10, -5] and [10, 10, 5]
