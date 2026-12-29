Feature: Ellipse

  @ELLIPSE-01
  Rule: An ellipse has its length along x and its width along y

    @cad
    Scenario Outline: Measure an extruded ellipse
      # ---
      # description: >-
      #   Checks both directions, because the programs want to know which axis is the longest. Equal
      #   sizes give a circle.
      # ---
      Given the sketch on Plane.XY
        """
        Ellipse(<size>)
        """
      And the model sketch.extrude(10)
      Then every backend measures 1 solid
      And it lies between <minimum> and <maximum>
      And its volume is 10*pi*<area> mm3

      Examples:
        | size   | minimum        | maximum      | area  |
        | 60, 30 | [-30, -15, 0]  | [30, 15, 10] | 30*15 |
        | 30, 60 | [-15, -30, 0]  | [15, 30, 10] | 30*15 |
        | 30, 30 | [-15, -15, 0]  | [15, 15, 10] | 15*15 |

    Scenario: Refuse a width of zero
      # ---
      # description: >-
      #   Checks that a width of zero is refused when the author writes it.
      # ---
      When I write Ellipse(60, 0)
      Then it is refused because width must be greater than 0
