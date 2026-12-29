Feature: Mirror on a sketch

  @MIRROR-03
  Rule: mirror draws the image of a 2D shape about an axis of the sketch

    Scenario Outline: Commands for a shape and its image
      # ---
      # description: >-
      #   Checks that the program mirrors the curves itself when the shape and its image are in one
      #   drawing, so the design knows that they belong together.
      # ---
      Given the sketch on Plane.XY
        """
        <drawing>
        """
      When I write sketch.extrude(5)
      Then SolidCraft uses <solidcraft>
      And MitCAD uses <mitcad>

      Examples:
        | drawing                                                                          | solidcraft                                                                       | mitcad                              |
        | Circle(d=8).at(x=15).mirror(Axis.Y)                                              | sketch.create, sketch.circle.center, sketch.mirror, sketch.finish, solid.extrude | sketch, sketch.mirror, extrude      |

    @cad
    Scenario Outline: Measure a shape with its image
      # ---
      # description: >-
      #   Mirrors a circle, half an outline that lies on the mirror line, a shape across that line, a
      #   pattern, and a shape with something cut out. A bar that is mirrored with its pattern must
      #   go around the other way.
      # ---
      Given the sketch on Plane.XY
        """
        <drawing>
        """
      And the model sketch.extrude(5)
      Then every backend measures 1 solid
      And it lies between <minimum> and <maximum>
      And its volume is 5*(<area>) mm3

      Examples:
        | drawing                                                                             | minimum         | maximum       | area               |
        | Circle(d=8).at(x=15).mirror(Axis.Y)                                                 | [-19, -4, 0]    | [19, 4, 5]    | 2*pi*4**2          |
        | Circle(d=8).at(x=5, y=15).mirror(Axis.X)                                            | [1, -19, 0]     | [9, 19, 5]    | 2*pi*4**2          |
        | Outline(0, 0).right(10).up(5, radius=2).left(10).close().mirror(Axis.Y)             | [-10, 0, 0]     | [10, 5, 5]    | 100 - 2*(4 - pi)   |
        | Rectangle(12, 4).at(x=4).mirror(Axis.Y)                                             | [-10, -2, 0]    | [10, 2, 5]    | 80                 |
        | Rectangle(6, 2).at(x=20).pattern(Circular(3, angle=90)).mirror(Axis.Y).at(x=-20)    | [-23, -1, 0]    | [23, 23, 5]   | 5*12               |
        | (Rectangle(8, 8) - Circle(d=4)).at(x=15).mirror(Axis.Y)                             | [-19, -4, 0]    | [19, 4, 5]    | 2*(64 - 4*pi)      |

    @cad
    Scenario Outline: Cut with a shape and its image
      # ---
      # description: >-
      #   Cuts two holes, and only the image of a hole that is not drawn itself.
      # ---
      Given the sketch on Plane.XY
        """
        hole = Circle(d=8).at(x=15)
        Rectangle(60, 40) - <holes>
        """
      And the model sketch.extrude(5)
      Then every backend measures 1 solid
      And its volume is 5*(2400 - <count>*pi*4**2) mm3

      Examples:
        | holes                                  | count |
        | hole - hole.mirror(Axis.Y)             | 2     |
        | (hole + hole.mirror(Axis.Y))           | 2     |

    @cad
    Scenario: Repeat a shape with its image
      # ---
      # description: >-
      #   Repeats two bars that are each other's image. A program cannot repeat what another command
      #   made, so CBF draws the image itself then.
      # ---
      Given the sketch on Plane.XY
        """
        bar = Rectangle(6, 2).at(x=5)
        (bar + bar.mirror(Axis.Y)).pattern(Linear(3, y=10))
        """
      And the model sketch.extrude(5)
      Then every backend measures 1 solid
      And it lies between [-8, -1, 0] and [8, 21, 5]
      And its volume is 5*6*12 mm3

    Scenario Outline: Refuse something that is no line of the sketch
      # ---
      # description: Checks that a sketch only takes its own two axes as a mirror line.
      # ---
      When I write Circle(d=8).mirror(<axis>)
      Then it is refused because "Axis.X or Axis.Y"

      Examples:
        | axis     |
        | Axis.Z   |
        | Plane.YZ |
