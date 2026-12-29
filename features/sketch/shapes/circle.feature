Feature: Circle

  @CIRCLE-01
  Rule: A circle takes a diameter or a radius, and has its center at the origin

    @cad
    Scenario Outline: Measure an extruded circle
      Given the sketch on Plane.XY
        """
        Circle(<size>)
        """
      And the model sketch.extrude(10)
      Then every backend measures 1 solid
      And it lies between [-4, -4, 0] and [4, 4, 10]
      And its volume is pi*4**2*10 mm3

      Examples:
        | size |
        | d=8  |
        | r=4  |

    Scenario: Refuse both
      When I write Circle(d=8, r=4)
      Then it is refused because it needs either d or r
