Feature: Edges between two faces

  A round of radius r along a straight edge takes away (1 - pi/4)*r**2 mm2; a chamfer of
  1 mm takes away 0.5 mm2.

  Background:
    Given the shapes
      """
      plate = Box(60, 40, 10)
      hole = Cylinder(d=12, h=20)
      left = hole.move(x=-15)
      right = hole.move(x=15)
      rounded = plate.fillet(5, Edges.along(plate, Axis.Z))
      """

  @EDGE-01
  Rule: Edges.between gives the edges where two faces meet

    @cad
    Scenario Outline: Round the rim of a hole, wherever the solid is
      Given the model <model>
      Then every backend measures 1 solid
      And its volume is 60*40*10 - pi*6**2*10 - 2*pi*(6*(1 - pi/4) + 5/6 - pi/4) mm3

      Examples:
        | model                                                                             |
        | (plate - hole).fillet(1, Edges.between(plate.top, hole.side))                     |
        | (plate - hole).fillet(1, Edges.between(hole.side, plate.bottom))                  |
        | (plate - hole).move(x=5).rotate(x=30).fillet(1, Edges.between(plate.top, hole.side)) |

    @cad
    Scenario: Refuse faces that do not meet
      Given the model plate.fillet(1, Edges.between(plate.top, plate.bottom))
      Then every backend refuses because No edge found for Edges.between(Box.top, Box.bottom)

    @cad
    Scenario: Refuse an edge that was cut away
      Given the model (plate - Box(20, 60, 20).move(x=30)).fillet(1, Edges.between(plate.top, plate.right))
      Then every backend refuses because No edge found for Edges.between(Box.top, Box.right)

  @EDGE-04
  Rule: A face belongs to a shape as it is at that moment

    @cad
    Scenario: A moved shape means only that place
      Given the model (plate - left - right).fillet(1, Edges.between(plate.top, right.side))
      Then every backend measures 1 solid
      And its volume is 24000 - 2*pi*6**2*10 - 2*pi*(6*(1 - pi/4) + 5/6 - pi/4) mm3

    @cad
    Scenario: The side of a rounded box includes its round corners
      Given the model rounded.fillet(1, Edges.between(rounded.side, rounded.top))
      Then every backend measures 1 solid
      And its volume is 24000 - (4 - pi)*5**2*10 - 160*(1 - pi/4) - 2*pi*(5*(1 - pi/4) - 5/6 + pi/4) mm3

    @cad
    Scenario: The side of a rounded box that was moved
      Given the model rounded.move(x=9).fillet(1, Edges.between(rounded.move(x=9).side, rounded.move(x=9).top))
      Then every backend measures 1 solid
      And its volume is 24000 - (4 - pi)*5**2*10 - 160*(1 - pi/4) - 2*pi*(5*(1 - pi/4) - 5/6 + pi/4) mm3

    @cad
    Scenario Outline: Refuse to guess which place is meant
      Given the model <model>
      Then every backend refuses because <reason>

      Examples:
        | model                                                                                | reason                           |
        | (plate - left - right).fillet(1, Edges.between(plate.top, hole.side))                | that is not in this solid        |
        | plate.move(x=5).fillet(1, Edges.around(plate.top))                                   | or not at that place             |
        | ((plate - hole) + (plate - hole).move(x=99)).fillet(1, Edges.between(plate.top, hole.side)) | that is at 2 places in this solid |

    Scenario Outline: Refuse a face that is not there
      When I write <model>
      Then it is refused because "<message>"

      Examples:
        | model                                              | message                              |
        | plate.fillet(1, Edges.around((plate - hole).top))  | A combined solid has no top of its own |
        | plate.fillet(1, Edges.around(hole.left))           | A Cylinder has no left               |
        | plate.fillet(1, Edges.around(plate))               | such as plate.top                    |
        | plate.fillet(1)                                    | Choose the edges                     |
