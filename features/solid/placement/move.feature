Feature: Move

  @PLACE-01
  Rule: move adds an offset to the position of a solid

    Scenario: A moved solid is created in its final position
      # ---
      # description: Checks that two moves leave no move in the design of either program.
      # ---
      Given the model Box(10, 10, 10).move(x=5).move(x=1, z=2)
      Then SolidCraft uses solid.box
      And MitCAD uses box

    @cad
    Scenario: Measure a moved box
      # ---
      # description: Checks that moves add up, also when they go along different axes.
      # ---
      Given the model Box(10, 10, 10).move(x=5).move(x=1, z=2)
      Then every backend measures 1 solid
      And it lies between [1, -5, -3] and [11, 5, 7]
