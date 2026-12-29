Feature: Pattern on a sketch

  @SKETCH-05
  Rule: A pattern on a sketch draws every copy

    Scenario: A pattern takes the place of its shape
      # ---
      # description: >-
      #   Checks that a circle is not drawn a second time when a pattern is made of it, and that all
      #   circles are in one sketch.
      # ---
      Given the sketch on Plane.XY
        """
        hole = Circle(d=8)
        hole.pattern(Linear(3, x=20))
        """
      When I write sketch.extrude(5)
      Then SolidCraft uses sketch.create, sketch.circle.center, sketch.circle.center, sketch.circle.center, sketch.finish, solid.extrude
      And MitCAD uses sketch, extrude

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
        | Rectangle(6, 2).pattern(Linear(2, x=10)).pattern(Linear(3, y=5))         | [-3, -1, 0]   | [13, 11, 5] | 6     |

    @cad
    Scenario Outline: Measure a pattern of a combined shape
      # ---
      # description: >-
      #   Repeats rings, and cuts with rings, so that a pattern also works for a shape that has a
      #   hole itself. The last drawing keeps what a row shares with a bar.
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
