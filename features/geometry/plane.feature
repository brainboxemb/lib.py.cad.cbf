Feature: Plane

  @PLANE-01
  Rule: A plane tells where the sketch lies and which way an extrude goes
    # ---
    # notes: >-
    #   The programs have a different XZ plane of their own. CBF always gives the origin and
    #   both directions, and this checks that the result is the same.
    # architecture: [ARCH-SKETCH-01]
    # ---

    @cad
    Scenario Outline: Extrude from each plane
      # ---
      # description: >-
      #   Draws a rectangle beside the origin and extrudes it. The bounding box then shows where x
      #   and y of the sketch point, which way the extrude goes, and what offset does.
      # ---
      Given the sketch on <plane>
        """
        Rectangle(60, 40).at(x=30, y=20)
        """
      And the model sketch.extrude(5)
      Then every backend measures 1 solid
      And it lies between <minimum> and <maximum>

      Examples:
        | plane               | minimum      | maximum      |
        | Plane.XY            | [0, 0, 0]    | [60, 40, 5]  |
        | Plane.XZ            | [0, -5, 0]   | [60, 0, 40]  |
        | Plane.YZ            | [0, 0, 0]    | [5, 60, 40]  |
        | Plane.XY.offset(3)  | [0, 0, 3]    | [60, 40, 8]  |
        | Plane.XZ.offset(3)  | [0, -8, 0]   | [60, -3, 40] |
        | Plane.YZ.offset(-3) | [-3, 0, 0]   | [2, 60, 40]  |
