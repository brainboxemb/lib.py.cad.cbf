Feature: Tapered box

  @TAPER-01
  Rule: A tapered box has its own size at the top, and the center of its bounding box at the origin

    Scenario: Commands for a tapered box
      # ---
      # description: >-
      #   SolidCraft has a command for it, and MitCAD goes from one rectangle to another.
      # ---
      Given the model TaperedBox(60, 40, 20, top_length=40, top_width=20)
      Then SolidCraft uses solid.wedge, solid.move
      And MitCAD uses sketch, sketch, loft

    @cad
    Scenario Outline: Measure a tapered box
      # ---
      # description: >-
      #   Makes the top smaller, larger, and larger one way only. The largest end decides how large
      #   the bounding box is.
      # ---
      Given the model TaperedBox(60, 40, 20, top_length=<length>, top_width=<width>)
      Then every backend measures 1 solid
      And it lies between <minimum> and <maximum>
      And its volume is 20/6*(60*40 + <length>*<width> + (60 + <length>)*(40 + <width>)) mm3

      Examples:
        | length | width | minimum         | maximum      |
        | 40     | 20    | [-30, -20, -10] | [30, 20, 10] |
        | 80     | 50    | [-40, -25, -10] | [40, 25, 10] |
        | 40     | 60    | [-30, -30, -10] | [30, 30, 10] |
        | 60     | 20    | [-30, -20, -10] | [30, 20, 10] |
        | 60     | 40    | [-30, -20, -10] | [30, 20, 10] |

    @cad
    Scenario: Put a tapered box on a straight one
      # ---
      # description: Stands on its bottom, on a box of the same length and width.
      # ---
      Given the model Box(60, 40, 5, anchor=Anchor.TOP) + TaperedBox(60, 40, 20, top_length=40, top_width=20, anchor=Anchor.BOTTOM)
      Then every backend measures 1 solid
      And it lies between [-30, -20, -5] and [30, 20, 20]
      And its volume is 60*40*5 + 20/6*(60*40 + 40*20 + 100*60) mm3

    Scenario Outline: Refuse wrong sizes
      # ---
      # description: Checks that every size must be greater than 0. A ridge has no top face.
      # ---
      When I write TaperedBox(<sizes>)
      Then it is refused because <name> must be greater than 0

      Examples:
        | sizes                                | name       |
        | 0, 40, 20, top_length=9, top_width=9 | length     |
        | 60, 40, 20, top_length=0, top_width=9 | top_length |
        | 60, 40, 20, top_length=9, top_width=0 | top_width  |

  @TAPER-02
  Rule: A tapered box has the faces of a box, and its sides lean
    # ---
    # notes: >-
    #   SolidCraft numbers the faces, and the order depends on the sizes. So CBF looks which way
    #   each face looks.
    # probes: [PROBE-WEDGE-01]
    # ---

    @cad
    Scenario Outline: Choose each face
      # ---
      # description: >-
      #   Cuts off the lower edge of one side. We see at which side the box became smaller. The top has
      #   other sizes in each box, because SolidCraft then numbers the faces in another way.
      # ---
      Given the model TaperedBox(60, 40, 20, top_length=<length>, top_width=<width>).chamfer(1, Edges.between(this.<side>, this.bottom))
      Then every backend measures 1 solid
      And its volume is 20/6*(60*40 + <length>*<width> + (60 + <length>)*(40 + <width>)) - <edge>/2*2/5**0.5 mm3

      Examples:
        | length | width | side  | edge |
        | 40     | 40    | right | 40   |
        | 40     | 40    | left  | 40   |
        | 60     | 20    | front | 60   |
        | 60     | 20    | back  | 60   |

    @cad
    Scenario Outline: Drill in the top and the bottom
      # ---
      # description: Drills in the two faces that are flat to the axes, for two shapes of the top.
      # ---
      Given the model TaperedBox(60, 40, 20, top_length=<length>, top_width=<width>).hole(this.<face>, d=6, depth=5)
      Then every backend measures 1 solid
      And its volume is 20/6*(60*40 + <length>*<width> + (60 + <length>)*(40 + <width>)) - pi*3**2*5 mm3

      Examples:
        | length | width | face   |
        | 40     | 20    | top    |
        | 40     | 20    | bottom |
        | 70     | 50    | top    |

    Scenario: Refuse to drill in a side
      # ---
      # description: The sides lean, and CBF does not calculate where they are.
      # ---
      When I write TaperedBox(60, 40, 20, top_length=40, top_width=20).hole(this.right, d=3, depth=5)
      Then it is refused because "hole needs one flat face"

    @cad
    Scenario: Round the upright edges
      # ---
      # description: Chooses the four edges between the sides, as for a box. They lean as well.
      # ---
      Given the model TaperedBox(60, 40, 20, top_length=60, top_width=40).fillet(5, Edges.along(Axis.Z))
      Then every backend measures 1 solid
      And its volume is 20*(60*40 - (4 - pi)*25) mm3
