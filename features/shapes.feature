Feature: Basic shapes

  @BOX-01
  Rule: A box has its center at the origin

    Scenario: Commands for a box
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
      Given the model Box(60, 40, 10)
      Then every backend measures 1 solid
      And it lies between [-30, -20, -5] and [30, 20, 5]
      And its volume is 60*40*10 mm3

  @BOX-02
  Rule: Every size of a box is greater than zero

    Scenario Outline: Refuse a wrong size
      When I write <model>
      Then it is refused because <name> must be greater than 0

      Examples:
        | model           | name   |
        | Box(0, 40, 10)  | length |
        | Box(60, -1, 10) | width  |
        | Box(60, 40, 0)  | height |

  @CYL-01
  Rule: A cylinder has its center at the origin and stands along its axis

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
