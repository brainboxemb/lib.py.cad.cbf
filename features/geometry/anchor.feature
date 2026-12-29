Feature: Anchor

  @ANCHOR-01
  Rule: anchor chooses the point of the bounding box that is put at the origin

    Scenario: A shape with an anchor is created in its final position
      # ---
      # description: Checks that an anchor adds no move to the design in either program.
      # ---
      Given the model Box(60, 40, 10, anchor=Anchor.BOTTOM)
      Then SolidCraft uses solid.box
      And MitCAD uses box

    @cad
    Scenario Outline: Measure a box with an anchor
      # ---
      # description: >-
      #   Checks that the chosen side or corner lies at the origin. There is a row for every side
      #   and one for a corner.
      # ---
      Given the model Box(60, 40, 10, anchor=Anchor.<anchor>)
      Then every backend measures 1 solid
      And it lies between <minimum> and <maximum>

      Examples:
        | anchor            | minimum         | maximum      |
        | LEFT              | [0, -20, -5]    | [60, 20, 5]  |
        | RIGHT             | [-60, -20, -5]  | [0, 20, 5]   |
        | FRONT             | [-30, 0, -5]    | [30, 40, 5]  |
        | BACK              | [-30, -40, -5]  | [30, 0, 5]   |
        | BOTTOM            | [-30, -20, 0]   | [30, 20, 10] |
        | TOP               | [-30, -20, -10] | [30, 20, 0]  |
        | FRONT_BOTTOM_LEFT | [0, 0, 0]       | [60, 40, 10] |

    @cad
    Scenario Outline: Every basic shape can stand on the XY plane
      # ---
      # description: >-
      #   Checks that anchor works for every other basic shape. The cone is wider at the top,
      #   because its widest end must count.
      # ---
      Given the model <shape>
      Then every backend measures 1 solid
      And it lies between <minimum> and <maximum>

      Examples:
        | shape                                              | minimum       | maximum      |
        | Cylinder(d=8, h=20, anchor=Anchor.BOTTOM)          | [-4, -4, 0]   | [4, 4, 20]   |
        | Sphere(d=20, anchor=Anchor.BOTTOM)                 | [-10, -10, 0] | [10, 10, 20] |
        | Cone(d=20, top_d=40, h=30, anchor=Anchor.BOTTOM)   | [-20, -20, 0] | [20, 20, 30] |
        | Torus(major=30, minor=5, anchor=Anchor.BOTTOM)     | [-35, -35, 0] | [35, 35, 10] |

    @cad
    Scenario Outline: The anchor is chosen after the axis
      # ---
      # description: >-
      #   Checks that BOTTOM means the bottom of the shape as it lies, and not the end of the
      #   cylinder that was at the bottom before it was turned.
      # ---
      Given the model Cylinder(d=8, h=20, axis=<axis>, anchor=<anchor>)
      Then every backend measures 1 solid
      And it lies between <minimum> and <maximum>

      Examples:
        | axis   | anchor        | minimum      | maximum    |
        | Axis.X | Anchor.BOTTOM | [-10, -4, 0] | [10, 4, 8] |
        | Axis.X | Anchor.LEFT   | [0, -4, -4]  | [20, 4, 4] |
        | Axis.Y | Anchor.FRONT  | [-4, 0, -4]  | [4, 20, 4] |

  @ANCHOR-02
  Rule: The anchor is the origin of the shape, for at and for rotate

    @cad
    Scenario: Put the bottom of a box at a height
      # ---
      # description: >-
      #   Checks that at puts the anchor at the position, and not the center of the box.
      # ---
      Given the model Box(20, 10, 6, anchor=Anchor.BOTTOM).move(z=5).at(z=20)
      Then every backend measures 1 solid
      And it lies between [-10, -5, 20] and [10, 5, 26]

    @cad
    Scenario: Turn a box around its left side
      # ---
      # description: >-
      #   Checks that a box with an anchor turns around that anchor, and not around its center.
      # ---
      Given the model Box(20, 10, 6, anchor=Anchor.LEFT).rotate(z=90)
      Then every backend measures 1 solid
      And it lies between [-5, 0, -3] and [5, 20, 3]
