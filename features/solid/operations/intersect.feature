Feature: Intersect

  @INTER-01
  Rule: a & b keeps only the material that both solids have

    Scenario: Commands for a box with round corners
      # ---
      # description: Checks that an intersection is one command in each program.
      # ---
      Given the model Box(20, 20, 20) & Sphere(d=25)
      Then SolidCraft uses solid.box, solid.sphere, solid.combine
      And MitCAD uses box, sphere, combine

    @cad
    Scenario: Measure two boxes that overlap
      # ---
      # description: >-
      #   Moves the second box in two directions by different distances, so that both the size and
      #   the place of the shared part are checked.
      # ---
      Given the model Box(20, 20, 20) & Box(20, 20, 20).move(x=5, y=8)
      Then every backend measures 1 solid
      And it lies between [-5, -2, -10] and [10, 10, 10]
      And its volume is 15*12*20 mm3

    @cad
    Scenario: Three solids keep what all three have
      # ---
      # description: >-
      #   Checks that a third solid makes the result smaller again. The second and the third box
      #   are moved to opposite sides, so each cuts off another end.
      # notes: >-
      #   Several tools count as one shape. One command with two tools would keep what the
      #   first solid shares with either of them, so this must stay two intersections.
      # ---
      Given the model Box(10, 10, 10) & Box(10, 10, 10).move(x=2) & Box(10, 10, 10).move(x=-2)
      Then every backend measures 1 solid
      And it lies between [-3, -5, -5] and [3, 5, 5]

    @cad
    Scenario: Keep the parts that lie in one of two joined solids
      # ---
      # description: >-
      #   Checks that an intersection with a joined solid keeps what lies in either part, also
      #   when those parts do not touch.
      # ---
      Given the model Box(60, 10, 10) & (Box(10, 20, 20).move(x=-20) + Box(10, 20, 20).move(x=20))
      Then the total volume in every backend is 2*10**3 mm3

  @INTER-02
  Rule: Solids that share no material are refused

    @cad
    Scenario Outline: Refuse solids that are apart or only touch
      # ---
      # description: >-
      #   Checks that an intersection without any material is an error. A shared face at x=10 has
      #   no volume, so it counts as nothing too.
      # ---
      Given the model Box(10, 10, 10) & Box(10, 10, 10).move(x=<x>)
      Then every backend refuses because intersect

      Examples:
        | x  |
        | 50 |
        | 10 |
