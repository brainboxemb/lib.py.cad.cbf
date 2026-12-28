Feature: Edges around a face

  A round of radius r along a straight edge takes away (1 - pi/4)*r**2 mm2; a chamfer of
  1 mm takes away 0.5 mm2.

  Background:
    Given the shapes
      """
      plate = Box(60, 40, 10)
      hole = Cylinder(d=12, h=20)
      first = Box(20, 20, 10)
      second = Box(20, 20, 10).move(x=20)
      """

  @EDGE-02
  Rule: Edges.around gives every edge of a face, also the rims of its holes

    @cad
    Scenario: Cut off the edges of the top
      Given the model plate.chamfer(1, Edges.around(plate.top))
      Then every backend measures 1 solid
      And its volume is 60*40*9 + 2400 - 100 + 4/3 mm3

    @cad
    Scenario: Cut off the edges of a top with a hole
      Given the model (plate - hole).chamfer(1, Edges.around(plate.top))
      Then every backend measures 1 solid
      And its volume is 60*40*9 + 2400 - 100 + 4/3 - pi*6**2*10 - 2*pi*(6*0.5 + 1/6) mm3

    @cad
    Scenario: Cut off the edges of a top that a slot splits
      Given the model (plate - Box(10, 60, 10).move(z=5)).chamfer(1, Edges.around(plate.top))
      Then every backend measures 1 solid
      And its volume is 24000 - 10*40*5 - 2*(65 - 4/3) mm3

  @EDGE-05
  Rule: Flush faces that became one count as one face

    @cad
    Scenario Outline: Cut off the top edges of two boxes side by side
      Given the model (first + second).chamfer(1, Edges.around(<box>.top))
      Then every backend measures 1 solid
      And its volume is 40*20*10 - 60 + 4/3 mm3

      Examples:
        | box    |
        | first  |
        | second |

    @cad
    Scenario: Round the upright edges of the second box that are left
      Given the model (first + second).fillet(2, Edges.along(second, Axis.Z))
      Then every backend measures 1 solid
      And its volume is 40*20*10 - 2*(1 - pi/4)*2**2*10 mm3

    @cad
    Scenario: A flush face elsewhere is another face
      Given the model (first + second.move(x=20)).chamfer(1, Edges.around(first.top))
      Then the total volume in every backend is 2*20*20*10 - 40 + 4/3 mm3

    @cad
    Scenario: Refuse the top of a box when only the flush top beside it is left
      Given the model (first + (second - Box(20, 20, 5).move(x=20, z=2.5))).chamfer(1, Edges.around(second.top))
      Then every backend refuses because No edge found for Edges.around(Box.top)

    @cad
    Scenario: Refuse the round side of a second cylinder that became one with the first
      Given the model (hole + hole.move(z=20)).fillet(1, Edges.around(hole.move(z=20).side))
      Then every backend refuses because No edge found for Edges.around(Cylinder.side)
