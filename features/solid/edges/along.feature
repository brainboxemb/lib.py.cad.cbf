Feature: Edges along an axis of a box

  Background:
    Given the shapes
      """
      plate = Box(60, 40, 10)
      hole = Cylinder(d=12, h=20)
      """

  @EDGE-03
  Rule: Edges.along gives only the four edges of the box itself

    @cad
    Scenario Outline: Round the edges along one axis
      # ---
      # description: >-
      #   Rounds the four edges of a plate along each axis in turn. The length of the edges in the
      #   volume shows which four were chosen.
      # ---
      Given the model plate.fillet(2, Edges.along(plate, <axis>))
      Then every backend measures 1 solid
      And its volume is 24000 - (4 - pi)*2**2*<length> mm3

      Examples:
        | axis   | length |
        | Axis.X | 60     |
        | Axis.Y | 40     |
        | Axis.Z | 10     |

    @cad
    Scenario: The upright edges of a pocket stay sharp
      # ---
      # description: >-
      #   Checks that the edges of a hole in the plate are not chosen, although they point the
      #   same way.
      # ---
      Given the model (plate - Box(20, 10, 20)).fillet(5, Edges.along(plate, Axis.Z))
      Then every backend measures 1 solid
      And its volume is 24000 - 20*10*10 - (4 - pi)*5**2*10 mm3

    Scenario: Refuse another shape
      # ---
      # description: Checks that a cylinder is refused, because it has no edges along an axis.
      # ---
      When I write hole.fillet(1, Edges.along(hole, Axis.Z))
      Then it is refused because "Edges.along needs a Box and an Axis"
