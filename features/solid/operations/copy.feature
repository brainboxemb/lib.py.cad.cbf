Feature: Use a shape again

  @COPY-01
  Rule: An operation leaves its shapes unchanged, so a shape can be used again

    Scenario Outline: Use a hole twice, with or without copy
      When I load a file with
        """
        from cbf import Box, Cylinder
        hole = Cylinder(d=8, h=20)
        model = Box(60, 40, 10) - hole - <second>
        """
      Then it is the same model as Box(60, 40, 10) - Cylinder(d=8, h=20) - Cylinder(d=8, h=20).move(x=15)

      Examples:
        | second                 |
        | hole.move(x=15)        |
        | hole.copy().move(x=15) |

    Scenario Outline: The result of an operation does not change its shapes
      When I load a file with
        """
        from cbf import Box, Cylinder
        hole = Cylinder(d=8, h=20)
        other = <operation>
        model = Box(60, 40, 10) - hole
        """
      Then it is the same model as Box(60, 40, 10) - Cylinder(d=8, h=20)

      Examples:
        | operation            |
        | hole.move(x=15)      |
        | hole.rotate(x=90)    |
        | hole - Box(1, 1, 1)  |
        | Box(9, 9, 9) - hole  |

    Scenario: A copy keeps the place and the origin
      Given the model Box(9, 9, 9).move(x=5).copy().rotate(z=90)
      Then it is the same model as Box(9, 9, 9).move(x=5).rotate(z=90)
