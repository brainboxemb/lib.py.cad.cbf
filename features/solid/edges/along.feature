Feature: Edges along one direction

  Background:
    Given the shapes
      """
      plate = Box(60, 40, 10)
      hole = Cylinder(d=12, h=20)
      """

  @EDGE-03
  Rule: Edges.along gives only edges of one shape, in one direction

    @cad
    Scenario Outline: Round the edges along one axis
      # ---
      # description: >-
      #   Rounds the four edges of a plate along each axis in turn. The length of the edges in the
      #   volume shows which four were chosen.
      # ---
      Given the model plate.fillet(2, Edges.along(<axis>))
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
      Given the model (plate - Box(20, 10, 20)).fillet(5, Edges.along(Axis.Z, of=plate))
      Then every backend measures 1 solid
      And its volume is 24000 - 20*10*10 - (4 - pi)*5**2*10 mm3

    @cad
    Scenario Outline: Round the upright edges of an extrude
      # ---
      # description: >-
      #   Rounds the edges of an outline with six corners, of which one points in.
      #   An edge of a separate hole must stay sharp. A corner that is already round in the
      #   sketch is left alone.
      # ---
      Given the sketch on Plane.XZ
        """
        Outline(0, 0).right(30).up(5).left(25<radius>).up(20).left(5).close()
        """
      And the shapes
        """
        corner = sketch.extrude(20)
        """
      And the model (corner - Box(4, 90, 2).move(x=15, z=2.5)).fillet(1, Edges.along(of=corner))
      Then every backend measures 1 solid
      And its volume is 20*(250 - 8 + (4 - pi)/4*(<change>)) mm3

      Examples:
        | radius     | change     |
        |            | 1 - 5      |
        | , radius=3 | 3**2 - 5   |

    @cad
    Scenario: Round the edges of an extrude without naming it again
      # ---
      # description: >-
      #   Rounds the four upright edges of an extrude. It has one direction, so it needs no
      #   axis, and it is the shape that is rounded, so it needs no of.
      # ---
      Given the sketch on Plane.XZ
        """
        Rectangle(30, 20)
        """
      And the model sketch.extrude(10).fillet(2, Edges.along())
      Then every backend measures 1 solid
      And its volume is 6000 - (4 - pi)*2**2*10 mm3

    Scenario: One choice for two shapes
      # ---
      # description: >-
      #   Checks that a choice without of is about the shape that it is used on, also when
      #   the same choice was used on another shape before.
      # ---
      Given the shapes
        """
        upright = Edges.along(Axis.Z)
        other = Box(20, 20, 20)
        both = plate.fillet(2, Edges.along(Axis.Z, of=plate))
        both = both + other.fillet(2, Edges.along(Axis.Z, of=other))
        """
      When I write plate.fillet(2, upright) + other.fillet(2, upright)
      Then it is the same model as both

    Scenario Outline: Refuse a shape or an axis that does not fit
      # ---
      # description: >-
      #   Checks that a cylinder is refused, because it has no edges along an axis, and a box
      #   without an axis, because it has three directions.
      # ---
      When I write <model>
      Then it is refused because "Edges.along needs a Box and an Axis"

      Examples:
        | model                                          |
        | hole.fillet(1, Edges.along(Axis.Z))            |
        | plate.fillet(1, Edges.along(Axis.Z, of=hole))  |
        | plate.fillet(1, Edges.along())                 |

    Scenario Outline: Refuse a combined solid when it is not clear which shape is meant
      # ---
      # description: >-
      #   Checks that CBF does not guess in a combined solid, because each shape in it can
      #   have edges in that direction.
      # ---
      When I write (plate - hole).fillet(1, Edges.along(<choice>))
      Then it is refused because "Edges.along needs to know which shape you mean"

      Examples:
        | choice                  |
        | Axis.Z                  |
        | Axis.Z, of=plate - hole |

    Scenario: Refuse a shape in the place of the axis
      # ---
      # description: >-
      #   Checks that the error says how to name a shape, for who writes the shape first.
      # ---
      When I write plate.fillet(1, Edges.along(plate))
      Then it is refused because "Name a shape in a combined solid with of"
