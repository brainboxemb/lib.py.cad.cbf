Feature: Extrude

  @EXTRUDE-01
  Rule: A distance goes to the side that the plane faces, or to the other side

    Scenario: Commands for a plate
      Given the sketch on Plane.XY
        """
        Rectangle(60, 40)
        """
      When I write sketch.extrude(10)
      Then SolidCraft receives
        """
        sketch.create: {plane: {origin: [0, 0, 0], x_dir: [1, 0, 0], y_dir: [0, 1, 0]}}
        sketch.line: {points: [[-30, -20], [30, -20], [30, 20], [-30, 20]], closed: true}
        sketch.finish: {}
        solid.extrude: {distance: 10, profiles: all, operation: new, body_name: Body1, touching: one_body}
        """
      And MitCAD uses sketch, extrude

    @cad
    Scenario Outline: Measure an extrude
      Given the sketch on Plane.XY
        """
        Rectangle(60, 40)
        """
      And the model sketch.extrude(<how>)
      Then every backend measures 1 solid
      And it lies between <minimum> and <maximum>
      And its volume is 60*40*10 mm3

      Examples:
        | how               | minimum         | maximum      |
        | 10                | [-30, -20, 0]   | [30, 20, 10] |
        | -10               | [-30, -20, -10] | [30, 20, 0]  |
        | 10, centered=True | [-30, -20, -5]  | [30, 20, 5]  |

    @cad
    Scenario: Cut ports into the front of a case
      Given the shapes
        """
        body = Box(95, 66, 24, anchor=Anchor.BOTTOM)
        """
      And the sketch on body.front
        """
        Rectangle(10, 4).at(-31.3, 9.5)
        Rectangle(8, 4).at(-16.5, 9.5)
        Rectangle(8, 4).at(-3, 9.5)
        """
      And the model body - sketch.extrude(-2)
      Then every backend measures 1 solid
      And its volume is 95*66*24 - 2*4*(10 + 8 + 8) mm3

    Scenario Outline: Refuse a height that is not right
      Given the sketch on Plane.XY
        """
        Circle(d=8)
        """
      When I write sketch.extrude(<how>)
      Then it is refused because <name> must be greater than 0

      Examples:
        | how                | name     |
        | 0                  | height   |
        | -10, centered=True | distance |

  @EXTRUDE-02
  Rule: An extrude has a bottom on the sketch, a top at the other end, and a side

    @cad
    Scenario Outline: Choose edges of an extrude
      Given the sketch on Plane.XY
        """
        Rectangle(60, 40)
        """
      And the shapes
        """
        plate = sketch.extrude(10)
        """
      And the model plate.fillet(2, <edges>)
      Then every backend measures 1 solid
      And its volume is 24000 - (4 - pi)*<length> + <corners> mm3

      Examples:
        | edges                                 | length | corners            |
        | Edges.between(plate.side, plate.side) | 40     | 0                  |
        | Edges.around(plate.top)               | 200    | 4*(5/3 - pi/2)*2**3 |

    @cad
    Scenario: Round the wall of a hole that crosses the outline
      Given the sketch on Plane.XY
        """
        Rectangle(60, 40) - Rectangle(20, 20).move(x=30)
        """
      And the shapes
        """
        plate = sketch.extrude(10)
        """
      And the model plate.fillet(2, Edges.between(plate.side, plate.side))
      Then every backend measures 1 solid
      And its volume is (2400 - 200)*10 - (6 - 2)*(4 - pi)*10 mm3

    @cad
    Scenario Outline: Top is the end that is not on the sketch
      Given the sketch on Plane.XY
        """
        Rectangle(60, 40)
        """
      And the shapes
        """
        plate = sketch.extrude(<height>)
        """
      And the sketch on plate.<face>
        """
        Circle(d=8)
        """
      And the model sketch.extrude(1)
      Then every backend measures 1 solid
      And it lies between <minimum> and <maximum>

      Examples:
        | height | face   | minimum       | maximum     |
        | 10     | top    | [-4, -4, 10]  | [4, 4, 11]  |
        | 10     | bottom | [-4, -4, -1]  | [4, 4, 0]   |
        | -10    | top    | [-4, -4, -11] | [4, 4, -10] |
        | -10    | bottom | [-4, -4, 0]   | [4, 4, 1]   |
