Feature: Placement

  @PLACE-01
  Rule: move adds an offset to the position of a shape

    Scenario: A moved shape is created in its final position
      Given the model Box(10, 10, 10).move(x=5).move(x=1, z=2)
      Then SolidCraft uses solid.box
      And MitCAD uses box

    @cad
    Scenario: Measure a moved box
      Given the model Box(10, 10, 10).move(x=5).move(x=1, z=2)
      Then every backend measures 1 solid
      And it lies between [1, -5, -3] and [11, 5, 7]

  @PLACE-02
  Rule: rotate turns a shape around its own origin, first around X, then Y, then Z

    Scenario: A rotated and moved hole is created in its final position
      Given the model Box(60, 40, 10) - Cylinder(d=8, h=20).rotate(x=90).move(x=15)
      Then SolidCraft uses solid.box, solid.cylinder
      And MitCAD uses box, cylinder, combine

    Scenario: SolidCraft needs one move for a rotated box
      Given the model Box(60, 40, 10).move(z=5).rotate(z=30).move(x=7)
      Then SolidCraft uses solid.box, solid.move
      And the reason for solid.move is "solid.box has no direction"
      And MitCAD uses box

    @cad
    Scenario: Measure a rotated and moved hole
      Given the model Box(60, 40, 10) - Cylinder(d=8, h=20).rotate(x=90).move(x=15)
      Then every backend measures 1 solid
      And its volume is 60*40*10 - pi*4**2*20 mm3

    @cad
    Scenario: Turn in place after a move
      Given the model Box(20, 10, 6).move(x=50).rotate(z=90)
      Then every backend measures 1 solid
      And it lies between [45, -10, -3] and [55, 10, 3]

    @cad
    Scenario: The order of the axes matters
      Given the model Box(20, 10, 6).rotate(x=90, z=90)
      Then every backend measures 1 solid
      And it lies between [-3, -10, -5] and [3, 10, 5]

    @cad
    Scenario: Cut with a rotated box
      Given the model Box(40, 40, 10) - Box(10, 10, 30).rotate(z=45)
      Then every backend measures 1 solid
      And its volume is 40*40*10 - 10*10*10 mm3

  @PLACE-03
  Rule: at puts the origin of a shape at a position, wherever the shape was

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
    Scenario: A cut shape keeps the origin of its first shape
      Given the model (Box(20, 20, 10).move(x=50) - Box(10, 20, 10).move(x=55)).at(x=10)
      Then every backend measures 1 solid
      And it lies between [0, -10, -5] and [10, 10, 5]
