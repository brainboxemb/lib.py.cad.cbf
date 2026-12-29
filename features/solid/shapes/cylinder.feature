Feature: Cylinder

  @CYL-01
  Rule: A cylinder has its center at the origin and stands along its axis, by default Z

    @cad
    Scenario: Measure a cylinder along Z
      # ---
      # description: >-
      #   Measures the default cylinder: it stands along Z, with its center at the origin.
      # ---
      Given the model Cylinder(d=8, h=20)
      Then every backend measures 1 solid
      And it lies between [-4, -4, -10] and [4, 4, 10]
      And its volume is pi*4**2*20 mm3

    @cad
    Scenario Outline: Measure a cylinder along X and Y
      # ---
      # description: >-
      #   Checks that axis turns the cylinder. Its height is much larger than its diameter, so the
      #   bounding box shows the direction.
      # ---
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
      # ---
      # description: Checks that r=4 and d=8 give the same cylinder.
      # ---
      Given the model Cylinder(r=4, h=20)
      Then it is the same model as Cylinder(d=8, h=20)

    Scenario: Refuse both
      # ---
      # description: >-
      #   Checks that CBF does not choose by itself when both a diameter and a radius are given.
      # ---
      When I write Cylinder(d=8, r=4, h=20)
      Then it is refused because it needs either d or r
