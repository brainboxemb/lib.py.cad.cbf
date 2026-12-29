Feature: Use a solid again

  @COPY-01
  Rule: at and rotate place the solid itself; everything else leaves it as it is

    Scenario Outline: Place a hole, and use it afterwards
      When I load a file with
        """
        from cbf import Box, Cylinder
        hole = Cylinder(d=8, h=20)
        <line>
        model = Box(60, 40, 10) - hole
        """
      Then it is the same model as Box(60, 40, 10) - <used>

      Examples: The solid itself
        | line               | used                              |
        | hole.at(x=15)      | Cylinder(d=8, h=20).at(x=15)      |
        | hole.rotate(x=90)  | Cylinder(d=8, h=20).rotate(x=90)  |

      Examples: Another solid
        | line                       | used                |
        | hole.move(x=15)            | Cylinder(d=8, h=20) |
        | hole.copy().at(x=15)       | Cylinder(d=8, h=20) |
        | other = hole - Box(1, 1, 1) | Cylinder(d=8, h=20) |
        | other = Box(9, 9, 9) - hole | Cylinder(d=8, h=20) |

    Scenario Outline: Three ways to a second hole
      When I load a file with
        """
        from cbf import Box, Cylinder
        hole = Cylinder(d=8, h=20).at(x=-15)
        model = Box(60, 40, 10) - hole - <second>
        """
      Then it is the same model as Box(60, 40, 10) - Cylinder(d=8, h=20).at(x=-15) - Cylinder(d=8, h=20).at(x=-15).at(x=15)

      Examples:
        | second               |
        | hole.move(x=30)      |
        | hole.copy().at(x=15) |
        | hole.at(x=15)        |

    Scenario: What you made before does not change
      When I load a file with
        """
        from cbf import Box, Cylinder
        hole = Cylinder(d=8, h=20)
        model = Box(60, 40, 10) - hole
        hole.at(x=15)
        """
      Then it is the same model as Box(60, 40, 10) - Cylinder(d=8, h=20)

    Scenario: A copy keeps the place and the origin
      Given the model Box(9, 9, 9).move(x=5).copy().rotate(z=90)
      Then it is the same model as Box(9, 9, 9).move(x=5).rotate(z=90)

  @COPY-02
  Rule: A shape is not combined with itself

    Python places both sides before it adds them, so both would be at the last place.

    Scenario Outline: Refuse to combine a shape with itself
      Given the shapes
        """
        hole = <shape>
        """
      When I write hole.at(x=-15) <operator> hole.at(x=15)
      Then it is refused because "combines a shape with itself"

      Examples:
        | shape               | operator |
        | Cylinder(d=8, h=20) | +        |
        | Cylinder(d=8, h=20) | -        |
        | Circle(d=8)         | +        |
        | Circle(d=8)         | &        |
