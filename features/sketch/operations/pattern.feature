Feature: Pattern on a sketch

  @SKETCH-05
  Rule: A pattern on a sketch repeats a 2D shape

    Scenario: A pattern takes the place of its shape
      # ---
      # description: >-
      #   Checks that a circle is not drawn a second time when a pattern is made of it, and that both
      #   programs get their own pattern command.
      # ---
      Given the sketch on Plane.XY
        """
        hole = Circle(d=8)
        hole.pattern(Linear(3, x=20))
        """
      When I write sketch.extrude(5)
      Then SolidCraft uses sketch.create, sketch.circle.center, sketch.pattern.rectangular, sketch.finish, solid.extrude
      And MitCAD uses sketch, sketch.rectangular_pattern, extrude

    Scenario: The first of two patterns is written out
      # ---
      # description: >-
      #   Checks a row that goes around. MitCAD cannot repeat copies on a sketch, so both programs
      #   get the circles of the row, and then one pattern of them.
      # ---
      Given the sketch on Plane.XY
        """
        Circle(d=2).at(x=9).pattern(Linear(2, x=5)).pattern(Circular(6))
        """
      When I write sketch.extrude(5)
      Then SolidCraft uses sketch.create, sketch.circle.center, sketch.circle.center, sketch.pattern.circular, sketch.finish, solid.extrude
      And MitCAD uses sketch, sketch.circular_pattern, extrude

    Scenario: Places left out on a sketch
      # ---
      # description: >-
      #   Leaves out one place in the middle and one at the end. The pattern stays one pattern. For the
      #   place in the middle SolidCraft makes the copy a construction line, and MitCAD removes it.
      #   The other row only becomes shorter.
      # ---
      Given the sketch on Plane.XY
        """
        Circle(d=2).pattern(Linear(4, x=5, skip=[1]))
        Circle(d=2).at(y=9).pattern(Linear(4, x=5, skip=[3]))
        """
      When I write sketch.extrude(5)
      Then SolidCraft uses sketch.create, sketch.circle.center, sketch.pattern.rectangular, sketch.construction, sketch.circle.center, sketch.pattern.rectangular, sketch.finish, solid.extrude
      And MitCAD uses sketch, sketch.rectangular_pattern, sketch.remove, sketch.rectangular_pattern, extrude

    @cad
    Scenario Outline: Measure a pattern of a 2D shape
      # ---
      # description: >-
      #   Repeats a bar with every layout. The bounding box shows where the last copy is and that
      #   the copies around a point turn along.
      # ---
      Given the sketch on Plane.XY
        """
        <drawing>
        """
      And the model sketch.extrude(5)
      Then every backend measures 1 solid
      And it lies between <minimum> and <maximum>
      And its volume is 5*<count>*12 mm3

      Examples:
        | drawing                                                                  | minimum       | maximum     | count |
        | Rectangle(6, 2).pattern(Linear(4, y=5))                                  | [-3, -1, 0]   | [3, 16, 5]  | 4     |
        | Rectangle(6, 2).pattern(Rectangular(3, 2, x=10, y=5, centered=True))     | [-13, -3.5, 0] | [13, 3.5, 5] | 6    |
        | Rectangle(6, 2).at(x=20).pattern(Circular(4))                            | [-23, -23, 0] | [23, 23, 5] | 4     |
        | Rectangle(6, 2).at(x=20).pattern(Circular(2, angle=90, center=(20, 10))) | [17, -1, 0]   | [31, 13, 5] | 2     |
        | Rectangle(6, 2).at(x=20).pattern(Circular(3, angle=-180))                | [-23, -23, 0] | [23, 1, 5]  | 3     |
        | Rectangle(6, 2).pattern(Linear(2, x=10)).pattern(Linear(3, y=5))         | [-3, -1, 0]   | [13, 11, 5] | 6     |
        | Rectangle(6, 2).pattern(Linear(4, y=5, skip=[0, 2]))                     | [-3, 4, 0]    | [3, 16, 5]  | 2     |
        | Rectangle(6, 2).at(x=20).pattern(Circular(4, skip=[1]))                  | [-23, -23, 0] | [23, 1, 5]  | 3     |

    @cad
    Scenario Outline: Measure a pattern of a combined shape
      # ---
      # description: >-
      #   Repeats rings, and cuts with rings, so that a pattern also works for a shape that has a
      #   hole itself. Copies may touch or lie over each other, and there may be more of them than
      #   the 500 that SolidCraft repeats. The last drawing keeps what a row shares with a bar.
      # ---
      Given the sketch on Plane.XY
        """
        <drawing>
        """
      And the model sketch.extrude(5)
      Then the total volume in every backend is 5*(<area>) mm3

      Examples:
        | drawing                                                                      | area                 |
        | (Circle(d=10) - Circle(d=6)).pattern(Linear(3, x=20))                        | 3*pi*(25 - 9)        |
        | Rectangle(60, 20) - (Circle(d=10) - Circle(d=6)).pattern(Linear(2, x=20))    | 1200 - 2*pi*(25 - 9) |
        | Rectangle(5, 5).pattern(Rectangular(3, 3, x=5, y=5))                         | 15*15                |
        | Rectangle(5, 5).pattern(Linear(4, x=3))                                      | 14*5                 |
        | Rectangle(1, 1).pattern(Rectangular(30, 20, x=2, y=2))                       | 600                  |
        | Rectangle(100, 2) & Rectangle(4, 10).pattern(Linear(3, x=20))                | 3*4*2                |

    @cad
    Scenario: A face of a segment with a name is on every copy
      # ---
      # description: >-
      #   Repeats an outline with a round corner and a named segment, and cuts off the edge between
      #   that wall and the top. It must happen on all three copies.
      # ---
      Given the sketch on Plane.XY
        """
        Outline(0, 0).right(10, name="front").up(6).left(10, radius=2).close().pattern(Linear(3, x=20))
        """
      And the shapes
        """
        block = sketch.extrude(5)
        """
      And the model block.chamfer(1, Edges.between(block.face("front"), block.top))
      Then every backend measures 1 solid
      And its volume is 3*(5*(60 - (4 - pi)) - 0.5*10) mm3

    @cad
    Scenario: A face with a name among many other shapes
      # ---
      # description: >-
      #   Draws three patterns, and cuts off an edge of the last one on all its copies. SolidCraft
      #   does not name the new curves in its answer when there are more than 20, so CBF asks again.
      # ---
      Given the sketch on Plane.XY
        """
        Circle(d=2).at(x=-20).pattern(Linear(30, y=5))
        Outline(0, 0).right(4, name="front").up(3).left(4).close().pattern(Linear(9, x=10))
        Outline(0, 20).right(4).up(3, name="end").left(4).close().pattern(Linear(9, x=10))
        """
      And the shapes
        """
        blocks = sketch.extrude(5)
        """
      And the model blocks.chamfer(1, Edges.between(blocks.face("end"), blocks.top))
      Then every backend measures 1 solid
      And its volume is 30*pi*5 + 18*4*3*5 - 9*0.5*3 mm3

    Scenario Outline: Refuse a layout that leaves the sketch
      # ---
      # description: >-
      #   Checks that a step along z and another axis are refused, and that pattern needs a layout
      #   here too.
      # ---
      When I write Circle(d=8).pattern(<layout>)
      Then it is refused because "<message>"

      Examples:
        | layout                      | message                   |
        | Linear(3, z=20)             | cannot leave the sketch   |
        | Rectangular(3, 2, x=1, z=2) | cannot leave the sketch   |
        | Circular(3, axis=Axis.X)    | cannot leave the sketch   |
        | 3                           | pattern needs a layout    |

    @cad
    Scenario Outline: Leave out the right places on a sketch
      # ---
      # description: >-
      #   Cuts holes with a pattern on a sketch, and fills the places where a hole must be with pins.
      #   The full plate only comes back when every hole is at the right place. The programs do not
      #   count a grid in the same order.
      # ---
      Given the sketch on Plane.XY
        """
        Circle(d=8).pattern(<layout>)
        """
      And the shapes
        """
        pin = Cylinder(d=8, h=10)
        """
      And the model Box(100, 60, 10) - sketch.extrude(30, centered=True) + (<pins>)
      Then every backend measures 1 solid
      And its volume is 60000 mm3

      Examples:
        | layout                                               | pins                                                                                   |
        | Linear(4, x=10, skip=[1])                            | pin + pin.move(x=20) + pin.move(x=30)                                                  |
        | Rectangular(3, 2, x=20, y=15, skip=[(2, 0), (1, 1)]) | pin + pin.move(x=20) + pin.move(y=15) + pin.move(x=40, y=15)                           |
        | Rectangular(3, 2, x=20, y=15, skip=[(0, 0), (1, 0)]) | pin.move(x=40) + pin.move(y=15) + pin.move(x=20, y=15) + pin.move(x=40, y=15)           |
        | Circular(4, center=(10, 0), skip=[1])                | pin + pin.move(x=20) + pin.move(x=10, y=10)                                            |

    @cad
    Scenario: Leave out a copy of an outline with a named segment
      # ---
      # description: >-
      #   Repeats an outline with a round corner after a pattern of circles, without its second copy.
      #   The wall with the name must still be found on the two copies that are left.
      # ---
      Given the sketch on Plane.XY
        """
        Circle(d=4).at(y=-20).pattern(Linear(5, x=10, skip=[2]))
        Outline(0, 0).right(10, name="front").up(6).left(10, radius=2).close().pattern(Linear(4, x=20, skip=[1]))
        """
      And the shapes
        """
        blocks = sketch.extrude(5)
        """
      And the model blocks.chamfer(1, Edges.between(blocks.face("front"), blocks.top))
      Then the total volume in every backend is 3*(5*(60 - (4 - pi)) - 0.5*10) + 4*pi*4*5 mm3
