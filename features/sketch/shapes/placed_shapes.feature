Feature: Place, repeat and mirror every 2D shape

  @SHAPE-01
  Rule: Every 2D shape is placed, repeated and mirrored in the same way

    Scenario Outline: Commands for a 2D shape
      # ---
      # description: >-
      #   Checks that the program draws a shape itself, with the commands that you use in CAD.
      # ---
      Given the sketch on Plane.XY
        """
        <shape>
        """
      When I write sketch.extrude(5)
      Then SolidCraft uses sketch.create, <solidcraft>, sketch.finish, solid.extrude
      And MitCAD uses sketch, <mitcad>, extrude

      Examples:
        | shape                              | solidcraft                   | mitcad         |
        | Slot(28, 8)                        | sketch.slot.center_to_center | sketch.slot    |
        | Ellipse(60, 30)                    | sketch.ellipse               | sketch.ellipse |
        | RegularPolygon(6, across_flats=13) | sketch.polygon.circumscribed | sketch.polygon |

    @cad
    Scenario Outline: Turn a shape beside the origin
      # ---
      # description: >-
      #   Turns every shape a quarter at x=50, so its length goes along y. The triangle then points to
      #   the left.
      # ---
      Given the sketch on Plane.XY
        """
        <shape>.at(x=50).rotate(90)
        """
      And the model sketch.extrude(5)
      Then every backend measures 1 solid
      And it lies between <minimum> and <maximum>
      And its volume is 5*(<area>) mm3

      Examples:
        | shape                              | minimum            | maximum          | area                 |
        | Slot(28, 8)                        | [46, -14, 0]       | [54, 14, 5]      | 20*8 + pi*4**2       |
        | Ellipse(60, 30)                    | [35, -30, 0]       | [65, 30, 5]      | pi*30*15             |
        | Rectangle(60, 40, radius=5)        | [30, -30, 0]       | [70, 30, 5]      | 2400 - (4 - pi)*5**2 |
        | RegularPolygon(3, across_flats=10) | [40, -8.660254, 0] | [55, 8.660254, 5] | 3*5**2*3**0.5       |

    @cad
    Scenario Outline: Repeat a shape
      # ---
      # description: >-
      #   Repeats every shape. A program also draws lines that only help, such as the line between the
      #   centers of a slot, and those are not repeated.
      # ---
      Given the sketch on Plane.XY
        """
        <shape>.pattern(Linear(3, y=12))
        """
      And the model sketch.extrude(5)
      Then every backend measures 1 solid
      And it lies between [-14, -4, 0] and [14, 28, 5]
      And its volume is 5*3*(<area>) mm3

      Examples:
        | shape                     | area                |
        | Slot(28, 8)               | 20*8 + pi*4**2      |
        | Ellipse(28, 8)            | pi*14*4             |
        | Rectangle(28, 8, radius=2) | 28*8 - (4 - pi)*2**2 |

    @cad
    Scenario Outline: Mirror a shape
      # ---
      # description: >-
      #   Mirrors every shape. The triangle points to the right, so its image points to the left.
      # ---
      Given the sketch on Plane.XY
        """
        <shape>.mirror(Axis.Y)
        """
      And the model sketch.extrude(5)
      Then every backend measures 1 solid
      And it lies between <minimum> and <maximum>
      And its volume is 5*2*(<area>) mm3

      Examples:
        | shape                                                       | minimum             | maximum           | area                 |
        | Slot(28, 8).at(x=20).rotate(90)                             | [-24, -14, 0]       | [24, 14, 5]       | 20*8 + pi*4**2       |
        | Ellipse(28, 8).at(x=20)                                     | [-34, -4, 0]        | [34, 4, 5]        | pi*14*4              |
        | Rectangle(28, 8, radius=2).at(x=20)                         | [-34, -4, 0]        | [34, 4, 5]        | 28*8 - (4 - pi)*2**2 |
        | RegularPolygon(3, across_flats=10).at(x=20).rotate(-90)     | [-30, -8.660254, 0] | [30, 8.660254, 5] | 3*5**2*3**0.5        |

    @cad
    Scenario Outline: Draw only the image of a shape
      # ---
      # description: >-
      #   Keeps only an image, while the first shape is used for something else. Then CBF draws the image itself,
      #   so a triangle must point the other way.
      # ---
      Given the sketch on Plane.XY
        """
        shape = <shape>
        (Rectangle(40, 40).at(x=-20) - shape) & shape.mirror(Axis.Y)
        """
      And the model sketch.extrude(5)
      Then every backend measures 1 solid
      And it lies between <minimum> and <maximum>

      Examples:
        | shape                                                   | minimum             | maximum           |
        | Slot(28, 8).at(x=20)                                    | [-34, -4, 0]        | [-6, 4, 5]        |
        | RegularPolygon(3, across_flats=10).at(x=20).rotate(-90) | [-30, -8.660254, 0] | [-15, 8.660254, 5] |
