Feature: Place a shape on a sketch

  @SKETCH-04
  Rule: at puts a shape at a position, and rotate turns it around its own origin

    @cad
    Scenario Outline: Place a rectangle on a sketch
      # ---
      # description: >-
      #   Checks at once, at twice, and a turn after at. The second at replaces the first, and the
      #   rectangle turns around its own center.
      # ---
      Given the sketch on Plane.XY
        """
        <drawing>
        """
      And the model sketch.extrude(5)
      Then every backend measures 1 solid
      And it lies between <minimum> and <maximum>

      Examples:
        | drawing                                  | minimum     | maximum    |
        | Rectangle(20, 10).at(x=5, y=2)           | [-5, -3, 0] | [15, 7, 5] |
        | Rectangle(20, 10).at(x=50).at(x=5)       | [-5, -5, 0] | [15, 5, 5] |
        | Rectangle(20, 10).at(x=5).rotate(90)     | [0, -10, 0] | [10, 10, 5] |
