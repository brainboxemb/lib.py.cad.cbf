Feature: Box

  @BOX-01
  Rule: A box has its center at the origin, its length along X, width along Y and height along Z

    Scenario: Commands for a box
      # ---
      # description: >-
      #   Checks how a box is written for each program. MitCAD puts it on a plane, and SolidCraft
      #   at a corner, so the numbers differ for the same box.
      # ---
      Given the model Box(60, 40, 10)
      Then SolidCraft receives
        """
        solid.box: {length: 60, width: 40, height: 10, corner: [-30, -20, -5], operation: new, body_name: Body1}
        """
      And MitCAD receives
        """
        F1: {type: box, corner: [-30, -20], length: 60, width: 40, height: 10, symmetric: false, operation: new_body, participants: [],
             plane: {origin: [0, 0, -5], normal: [0, 0, 1], x_axis: [1, 0, 0]}}
        """

    @cad
    Scenario: Measure a box
      # ---
      # description: >-
      #   Checks in the programs themselves that the box has its size and lies around the origin.
      #   The three sizes differ, so that swapped axes are noticed.
      # ---
      Given the model Box(60, 40, 10)
      Then every backend measures 1 solid
      And it lies between [-30, -20, -5] and [30, 20, 5]
      And its volume is 60*40*10 mm3

  @BOX-02
  Rule: Every size of a box is greater than zero

    Scenario Outline: Refuse a wrong size
      # ---
      # description: >-
      #   Checks that each of the three sizes is refused when it is zero or negative, with the
      #   name of that size.
      # ---
      When I write <model>
      Then it is refused because <name> must be greater than 0

      Examples:
        | model           | name   |
        | Box(0, 40, 10)  | length |
        | Box(60, -1, 10) | width  |
        | Box(60, 40, 0)  | height |
