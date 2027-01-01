Feature: Cut

  @CUT-01
  Rule: a - b removes the material of b from a

    Scenario: Commands for a plate with a hole
      # ---
      # description: >-
      #   Checks how the simplest cut is written for each program. Both cut with the
      #   cylinder directly, so the design has one step for the hole.
      # ---
      Given the model Box(60, 40, 10) - Cylinder(d=8, h=20)
      Then SolidCraft receives
        """
        solid.box: {length: 60, width: 40, height: 10, corner: [-30, -20, -5], operation: new, body_name: Body1}
        solid.cylinder: {diameter: 8, height: 20, base: [0, 0, -10], axis: [0, 0, 1], operation: cut, targets: [Body1]}
        """
      And MitCAD receives
        """
        F1: {type: box, corner: [-30, -20], length: 60, width: 40, height: 10, symmetric: false, operation: new_body, participants: [],
             plane: {origin: [0, 0, -5], normal: [0, 0, 1], x_axis: [1, 0, 0]}}
        F2: {type: cylinder, center: [0, 0], diameter: 8, height: 20, symmetric: false, operation: cut, participants: [F1.b0],
             plane: {origin: [0, 0, -10], normal: [0, 0, 1], x_axis: [1, 0, 0]}}
        """

    @cad
    Scenario: Measure a plate with a hole
      # ---
      # description: >-
      #   Checks that both programs make the same plate, with the volume that we calculated.
      # ---
      Given the model Box(60, 40, 10) - Cylinder(d=8, h=20)
      Then every backend measures 1 solid
      And it lies between [-30, -20, -5] and [30, 20, 5]
      And its volume is 60*40*10 - pi*4**2*10 mm3

    @cad
    Scenario: Cut with a solid that was cut itself
      # ---
      # description: >-
      #   Cuts with a block that has a hole in it. The material inside that hole must stay behind
      #   as a loose pin.
      # ---
      Given the model Box(20, 20, 20) - (Box(10, 10, 30) - Cylinder(d=4, h=30))
      Then every backend measures 2 solids
      And the total volume is 20**3 - 10*10*20 + pi*2**2*20 mm3

  @CUT-02
  Rule: A cut does not have to touch or leave one solid

    @cad
    Scenario: Cut beside the solid
      # ---
      # description: >-
      #   Checks that a cut that does not touch the solid changes nothing and is no error.
      # notes: >-
      #   MitCAD refuses a shape that cuts directly and misses. Then we make a body of it, and
      #   use a combine.
      # probes: [PROBE-CUT-02]
      # ---
      Given the model Box(10, 10, 10) - Box(5, 5, 5).move(x=50)
      Then every backend measures 1 solid
      And its volume is 10**3 mm3

    @cad
    Scenario: Cut a bar in two
      # ---
      # description: Checks that a cut may leave two loose pieces, and that both are kept.
      # ---
      Given the model Box(60, 10, 10) - Box(20, 20, 20)
      Then every backend measures 2 solids
      And the total volume is 40*10*10 mm3

    @cad
    Scenario: Cut everything away
      # ---
      # description: Checks that it is no error when nothing is left at the end of a model.
      # ---
      Given the model Box(10, 10, 10) - Box(20, 20, 20)
      Then every backend measures 0 solids

  @CUT-03
  Rule: Every cut works on the whole solid, also after an earlier cut split it
    # ---
    # notes: >-
    #   When a cut splits a solid, the CAD program keeps the name for one piece only. A second
    #   cut on that name misses the other piece, and gives no error.
    # probes: [PROBE-CUT-01]
    # ---

    Scenario: Commands for several cuts
      # ---
      # description: Checks that every hole is a cut of its own in the design, as you would make it.
      # ---
      Given the model Box(60, 40, 10) - Cylinder(d=8, h=20) - Cylinder(d=6, h=20).move(x=15)
      Then SolidCraft uses solid.box, solid.cylinder, solid.cylinder
      And MitCAD uses box, cylinder, cylinder

    Scenario: Cuts that a parameter can change stay together
      # ---
      # description: >-
      #   Checks that cuts are one step when a size of one of them follows a parameter. Another
      #   value can split the solid, and then a next cut would miss a piece.
      # ---
      When I load a file with
        """
        from cbf import Box, Cylinder, Parameter
        size = Parameter(8)
        model = Box(60, 40, 10) - Cylinder(d=size, h=20) - Cylinder(d=6, h=20).move(x=15)
        """
      Then SolidCraft uses parameters.add, solid.box, solid.cylinder, solid.cylinder, solid.combine
      And MitCAD uses add_parameter, box, cylinder, cylinder, combine

    @cad
    Scenario Outline: Cut more than once after the solid split
      # ---
      # description: >-
      #   Cuts a bar in pieces, and goes on with a cut in both halves, one that misses, and one
      #   that takes away the piece that kept the name. The warning is about the end.
      # probes: [PROBE-CUT-01, PROBE-CUT-02]
      # ---
      Given the shapes
        """
        bar = Box(100, 20, 10)
        slot = Box(5, 50, 50)
        """
      And the model bar - <cuts>
      Then every backend measures <pieces> solids
      And the total volume is <volume> mm3

      Examples:
        | cuts                                                               | pieces | volume               |
        | slot - Cylinder(d=6, h=20).at(x=-40) - Cylinder(d=6, h=20).at(x=40) | 2      | 19000 - 2*pi*3**2*10 |
        | Cylinder(d=6, h=20).at(x=-40) - slot - slot.copy().at(x=30)        | 3      | 18000 - pi*3**2*10   |
        | slot - Box(5, 5, 5).at(x=300) - Cylinder(d=6, h=20).at(x=40)       | 2      | 19000 - pi*3**2*10   |
        | slot - Box(60, 50, 50).at(x=-30) - Cylinder(d=6, h=20).at(x=40)    | 1      | 9500 - pi*3**2*10    |

    @cad
    Scenario Outline: Another size splits the solid
      # ---
      # description: >-
      #   Makes a slot deeper until it splits the bar, while another cut follows. That cut must be
      #   there, whichever half it is in.
      # ---
      When I load a file with
        """
        from cbf import Anchor, Box, Cylinder, Parameter
        deep = Parameter(5)
        bar = Box(100, 20, 10, anchor=Anchor.TOP)
        slot = Box(5, 50, deep, anchor=Anchor.TOP)
        model = bar - slot - Cylinder(d=6, h=40).at(x=<x>)
        """
      Then in every program there is 1 solid
      And its volume is 20000 - 5*20*5 - pi*3**2*10 mm3
      Then with deep = 20 mm in every program there are 2 solids
      And the total volume is 19000 - pi*3**2*10 mm3

      Examples:
        | x   |
        | -30 |
        | 30  |

    @cad
    Scenario Outline: Drill one half of a bar that was cut in two
      # ---
      # description: >-
      #   Cuts the middle out of a bar and then drills a hole in one of the two halves. The hole
      #   must be there, whichever half it is in.
      # notes: >-
      #   We do not know which half keeps the name. So the hole is drilled once in each half;
      #   a cut that misses a piece then fails in one of the two.
      # ---
      Given the model Box(60, 10, 10) - Box(20, 20, 20) - Cylinder(d=4, h=20).move(x=<x>)
      Then every backend measures 2 solids
      And the total volume is 40*10*10 - pi*2**2*10 mm3

      Examples:
        | x   |
        | 20  |
        | -20 |

  @CUT-04
  Rule: A solid that fell apart keeps all its pieces in the next operation
    # ---
    # notes: >-
    #   The programs go on with only the piece that kept the name, and give no error. The bar
    #   in the examples, Box(60, 10, 10) - Box(20, 20, 20), is two pieces of 20 x 10 x 10 mm.
    # probes: [PROBE-SPLIT-01, PROBE-SPLIT-02]
    # ---

    @cad
    Scenario Outline: Go on with a bar that was cut in two
      # ---
      # description: >-
      #   Cuts a bar in two, and then joins, cuts or intersects it with another solid. The volume
      #   shows whether both halves took part, also when the bar is the second solid or falls
      #   apart twice.
      # ---
      Given the model <model>
      Then the total volume in every backend is <volume> mm3

      Examples: The bar is the first solid
        | model                                                                | volume                         |
        | Box(60, 10, 10) - Box(20, 20, 20) + Box(30, 5, 5)                    | 4000 + 20*5*5                  |
        | (Box(60, 10, 10) - Box(20, 20, 20)) & Box(50, 4, 20)                 | 2*15*4*10                      |
        | Box(60, 10, 10) - Box(20, 20, 20) + Box(30, 5, 5) - Cylinder(d=2, h=30) | 4000 + 20*5*5 - pi*1**2*5   |

      Examples: The bar is the second solid
        | model                                                                | volume                         |
        | Box(30, 5, 5) + (Box(60, 10, 10) - Box(20, 20, 20))                  | 4000 + 20*5*5                  |
        | Box(50, 4, 20) - (Box(60, 10, 10) - Box(20, 20, 20))                 | 50*4*20 - 2*15*4*10            |
        | Box(50, 4, 20) & (Box(60, 10, 10) - Box(20, 20, 20))                 | 2*15*4*10                      |

      Examples: It falls apart twice, or by an intersection
        | model                                                                                        | volume             |
        | (Box(60, 10, 10) - Box(20, 20, 20) + Box(30, 2, 2) - Box(1, 20, 20)) + Box(3, 2, 2)          | 4000 + 20*2*2      |
        | (Box(60, 10, 10) & (Box(10, 20, 20).move(x=-20) + Box(10, 20, 20).move(x=20))) - Box(60, 4, 20) | 2*10*(100 - 40) |

    @cad
    Scenario: Refuse to go on when nothing is left
      # ---
      # description: >-
      #   Checks that joining a solid to nothing is an error, because then the model is probably
      #   wrong.
      # ---
      Given the model Box(10, 10, 10) - Box(20, 20, 20) + Box(5, 5, 5)
      Then every backend refuses because Nothing is left
