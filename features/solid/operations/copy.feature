Feature: Use a solid again

  @COPY-01
  Rule: at, move and rotate place the solid itself; everything else leaves it as it is

    Scenario Outline: Place a hole, and use it afterwards
      # ---
      # description: >-
      #   Writes one line with a hole and then cuts with that hole. The result shows whether the
      #   line changed the hole itself or made another solid.
      # ---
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
        | hole.move(x=15)    | Cylinder(d=8, h=20).at(x=15)      |
        | hole.rotate(x=90)  | Cylinder(d=8, h=20).rotate(x=90)  |

      Examples: Another solid
        | line                       | used                |
        | hole.copy().move(x=15)     | Cylinder(d=8, h=20) |
        | hole.copy().at(x=15)       | Cylinder(d=8, h=20) |
        | other = hole - Box(1, 1, 1) | Cylinder(d=8, h=20) |
        | other = Box(9, 9, 9) - hole | Cylinder(d=8, h=20) |

    Scenario Outline: Ways to a second hole
      # ---
      # description: >-
      #   Checks that at and move, with and without copy, all give the same plate with two holes.
      #   The first hole must stay where it was.
      # ---
      When I load a file with
        """
        from cbf import Box, Cylinder
        hole = Cylinder(d=8, h=20).at(x=-15)
        model = Box(60, 40, 10) - hole - <second>
        """
      Then it is the same model as Box(60, 40, 10) - Cylinder(d=8, h=20).at(x=-15) - Cylinder(d=8, h=20).at(x=-15).at(x=15)

      Examples:
        | second                 |
        | hole.copy().at(x=15)   |
        | hole.copy().move(x=30) |
        | hole.at(x=15)          |
        | hole.move(x=30)        |

    Scenario Outline: What you made before does not change
      # ---
      # description: >-
      #   Cuts a plate and moves the hole after that. The plate must keep the hole where it was
      #   cut.
      # ---
      When I load a file with
        """
        from cbf import Box, Cylinder
        hole = Cylinder(d=8, h=20)
        model = Box(60, 40, 10) - hole
        <line>
        """
      Then it is the same model as Box(60, 40, 10) - Cylinder(d=8, h=20)

      Examples:
        | line            |
        | hole.at(x=15)   |
        | hole.move(x=15) |

    Scenario: move goes on from the last place, also in a loop
      # ---
      # description: >-
      #   Cuts with the same hole in every step of a loop. Each step moves it on from where the
      #   step before left it.
      # ---
      When I load a file with
        """
        from cbf import Box, Cylinder
        hole = Cylinder(d=8, h=20)
        model = Box(60, 40, 10)
        for step in (5, 10):
            model -= hole.move(x=step)
        """
      Then it is the same model as Box(60, 40, 10) - Cylinder(d=8, h=20).move(x=5) - Cylinder(d=8, h=20).move(x=5).move(x=10)

    Scenario: A copy keeps the place and the origin
      # ---
      # description: >-
      #   Checks that a copy of a moved box is at the same place, and turns around the same point.
      # ---
      Given the model Box(9, 9, 9).move(x=5).copy().rotate(z=90)
      Then it is the same model as Box(9, 9, 9).move(x=5).rotate(z=90)

  @COPY-02
  Rule: A shape is not combined with itself
    # ---
    # notes: >-
    #   Python places both sides before it adds them, so both would be at the last place.
    # ---

    Scenario Outline: Refuse to combine a shape with itself
      # ---
      # description: >-
      #   Checks that placing one hole twice in the same line is refused. The author means two
      #   holes, but there is only one.
      # ---
      Given the shapes
        """
        hole = <shape>
        """
      When I write <first> <operator> <second>
      Then it is refused because "combines a shape with itself"

      Examples:
        | shape               | first          | operator | second          |
        | Cylinder(d=8, h=20) | hole.at(x=-15) | +        | hole.at(x=15)   |
        | Cylinder(d=8, h=20) | hole.at(x=-15) | -        | hole.at(x=15)   |
        | Cylinder(d=8, h=20) | hole           | +        | hole.move(x=30) |
        | Circle(d=8)         | hole.at(x=-15) | +        | hole.at(x=15)   |
        | Circle(d=8)         | hole.at(x=-15) | &        | hole.at(x=15)   |
        | Circle(d=8)         | hole           | +        | hole.move(x=30) |
