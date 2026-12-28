Feature: Cylinder

  @CYL-01
  Rule: A cylinder has its center at the origin and stands along its axis, by default Z

    @cad
    Scenario: Measure a cylinder along Z
      Given the model Cylinder(d=8, h=20)
      Then every backend measures 1 solid
      And it lies between [-4, -4, -10] and [4, 4, 10]
      And its volume is pi*4**2*20 mm3

    @cad
    Scenario Outline: Measure a cylinder along X and Y
      Given the model Cylinder(d=8, h=20, axis=<axis>)
      Then every backend measures 1 solid
      And it lies between <minimum> and <maximum>

      Examples:
        | axis   | minimum       | maximum    |
        | Axis.X | [-10, -4, -4] | [10, 4, 4] |
        | Axis.Y | [-4, -10, -4] | [4, 10, 4] |

  @CYL-02
  Rule: A cylinder takes a diameter or a radius

    Scenario: A radius is half a diameter
      Given the model Cylinder(r=4, h=20)
      Then it is the same model as Cylinder(d=8, h=20)

    Scenario: Refuse both
      When I write Cylinder(d=8, r=4, h=20)
      Then it is refused because it needs either d or r
