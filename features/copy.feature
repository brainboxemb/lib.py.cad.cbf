Feature: Use a shape again

  @COPY-01
  Rule: A shape is used once; a second use needs an explicit copy

    Scenario Outline: Refuse a second use
      When I load a file with
        """
        from cbf import Box, Cylinder
        hole = Cylinder(d=8, h=20)
        <first>
        model = Box(60, 40, 10) - <second>
        """
      Then the file is refused with "model.py, line 4: This shape was already used"

      Examples:
        | first                        | second         |
        | part = Box(9, 9, 9) - hole   | hole           |
        | part = hole - Box(9, 9, 9)   | hole           |
        | hole.move(x=15)              | hole           |
        | hole.rotate(x=90)            | hole           |
        | part = Box(9, 9, 9) - hole   | hole.move(x=1) |

    Scenario Outline: Copy before or after the first use
      When I load a file with
        """
        from cbf import Box, Cylinder
        hole = Cylinder(d=8, h=20)
        <copy_before>
        plate = Box(60, 40, 10) - hole
        model = plate - <second>
        """
      Then it is the same model as Box(60, 40, 10) - Cylinder(d=8, h=20) - Cylinder(d=8, h=20).move(x=15)

      Examples:
        | copy_before          | second                 |
        | other = hole.copy()  | other.move(x=15)       |
        |                      | hole.copy().move(x=15) |

    Scenario: A copy keeps the place and the origin
      Given the model Box(9, 9, 9).move(x=5).copy().rotate(z=90)
      Then it is the same model as Box(9, 9, 9).move(x=5).rotate(z=90)
