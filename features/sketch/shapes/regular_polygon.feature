Feature: Regular polygon

  @POLYGON-01
  Rule: A regular polygon stands on a side and is measured across its flats

    @cad
    Scenario Outline: Measure an extruded polygon
      # ---
      # description: >-
      #   Checks the size across the flats and that a side is at the bottom. The hexagon is the head of
      #   an M8 bolt. A pentagon has no opposite sides, so its size is twice the distance to a side.
      # ---
      Given the sketch on Plane.XY
        """
        RegularPolygon(<sides>, across_flats=<size>)
        """
      And the model sketch.extrude(10)
      Then every backend measures 1 solid
      And it lies between <minimum> and <maximum>
      And its volume is 10*<sides>*(<size>/2)**2*<tangent> mm3

      Examples:
        | sides | size | minimum                  | maximum                   | tangent               |
        | 4     | 10   | [-5, -5, 0]              | [5, 5, 10]                | 1                     |
        | 6     | 13   | [-7.505553, -6.5, 0]     | [7.505553, 6.5, 10]       | (1/3**0.5)            |
        | 5     | 13   | [-7.641208, -6.5, 0]     | [7.641208, 8.034442, 10]  | (5 - 2*5**0.5)**0.5   |

    Scenario Outline: Refuse something that is no polygon
      # ---
      # description: >-
      #   Checks that a number of sides that cannot be drawn is refused when the author writes it.
      # ---
      When I write RegularPolygon(<sides>, across_flats=13)
      Then it is refused because "<reason>"

      Examples:
        | sides | reason         |
        | 2     | 3 or more      |
        | 6.5   | a whole number |
