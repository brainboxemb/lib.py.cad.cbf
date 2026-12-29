Feature: Rotate

  @PLACE-02
  Rule: rotate turns a solid around its own origin, first around X, then Y, then Z

    Scenario: A rotated and moved hole is created in its final position
      # ---
      # description: >-
      #   Checks that a cylinder that is turned and moved is still made with one command in each
      #   program.
      # ---
      Given the model Box(60, 40, 10) - Cylinder(d=8, h=20).rotate(x=90).move(x=15)
      Then SolidCraft uses solid.box, solid.cylinder
      And MitCAD uses box, cylinder, combine

    Scenario: SolidCraft needs one move for a rotated box
      # ---
      # description: >-
      #   Checks the one case that SolidCraft cannot make directly. All moves and turns together
      #   must become one extra command, which says why it is there.
      # ---
      Given the model Box(60, 40, 10).move(z=5).rotate(z=30).move(x=7)
      Then SolidCraft uses solid.box, solid.move
      And the reason for solid.move is "solid.box has no direction"
      And MitCAD uses box

    @cad
    Scenario: Measure a rotated and moved hole
      # ---
      # description: >-
      #   Checks that the hole really lies along Y. It then stays inside the plate over its whole
      #   length of 20 mm.
      # ---
      Given the model Box(60, 40, 10) - Cylinder(d=8, h=20).rotate(x=90).move(x=15)
      Then every backend measures 1 solid
      And its volume is 60*40*10 - pi*4**2*20 mm3

    @cad
    Scenario: Turn in place after a move
      # ---
      # description: >-
      #   Checks that a box that was moved first turns around its own center, and does not swing
      #   around the origin.
      # ---
      Given the model Box(20, 10, 6).move(x=50).rotate(z=90)
      Then every backend measures 1 solid
      And it lies between [45, -10, -3] and [55, 10, 3]

    @cad
    Scenario: The order of the axes matters
      # ---
      # description: >-
      #   Checks that one rotation around two axes goes around X first. The other order would give
      #   another bounding box.
      # ---
      Given the model Box(20, 10, 6).rotate(x=90, z=90)
      Then every backend measures 1 solid
      And it lies between [-3, -10, -5] and [3, 10, 5]

    @cad
    Scenario: Cut with a rotated box
      # ---
      # description: >-
      #   Checks a tool that SolidCraft cannot make with one command, and so cannot use to cut
      #   directly.
      # ---
      Given the model Box(40, 40, 10) - Box(10, 10, 30).rotate(z=45)
      Then every backend measures 1 solid
      And its volume is 40*40*10 - 10*10*10 mm3
