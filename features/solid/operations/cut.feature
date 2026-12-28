Feature: Cut

  @CUT-01
  Rule: a - b removes the material of b from a

    Scenario: Commands for a plate with a hole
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
        F2: {type: cylinder, center: [0, 0], diameter: 8, height: 20, symmetric: false, operation: new_body, participants: [],
             plane: {origin: [0, 0, -10], normal: [0, 0, 1], x_axis: [1, 0, 0]}}
        F3: {type: combine, target: F1.b0, tools: [F2.b0], operation: cut, keep_tools: false, new_component: false}
        """

    @cad
    Scenario: Measure a plate with a hole
      Given the model Box(60, 40, 10) - Cylinder(d=8, h=20)
      Then every backend measures 1 solid
      And it lies between [-30, -20, -5] and [30, 20, 5]
      And its volume is 60*40*10 - pi*4**2*10 mm3

    @cad
    Scenario: Cut with a solid that was cut itself
      Given the model Box(20, 20, 20) - (Box(10, 10, 30) - Cylinder(d=4, h=30))
      Then every backend measures 2 solids
      And the total volume is 20**3 - 10*10*20 + pi*2**2*20 mm3

  @CUT-02
  Rule: A cut does not have to touch or leave one solid

    @cad
    Scenario: Cut beside the solid
      Given the model Box(10, 10, 10) - Box(5, 5, 5).move(x=50)
      Then every backend measures 1 solid
      And its volume is 10**3 mm3

    @cad
    Scenario: Cut a bar in two
      Given the model Box(60, 10, 10) - Box(20, 20, 20)
      Then every backend measures 2 solids
      And the total volume is 40*10*10 mm3

    @cad
    Scenario: Cut everything away
      Given the model Box(10, 10, 10) - Box(20, 20, 20)
      Then every backend measures 0 solids

  @CUT-03
  Rule: Every cut works on the whole solid, also after an earlier cut split it

    Scenario: Several holes become one cut
      Given the model Box(60, 40, 10) - Cylinder(d=8, h=20) - Cylinder(d=6, h=20).move(x=15)
      Then SolidCraft uses solid.box, solid.cylinder, solid.cylinder, solid.combine
      And MitCAD uses box, cylinder, cylinder, combine

    @cad
    Scenario Outline: Drill one half of a bar that was cut in two
      Given the model Box(60, 10, 10) - Box(20, 20, 20) - Cylinder(d=4, h=20).move(x=<x>)
      Then every backend measures 2 solids
      And the total volume is 40*10*10 - pi*2**2*10 mm3

      Examples:
        | x   |
        | 20  |
        | -20 |

  @CUT-04
  Rule: A solid that fell apart keeps all its pieces in the next operation

    The bar Box(60, 10, 10) - Box(20, 20, 20) is two pieces of 20 x 10 x 10 mm.

    @cad
    Scenario Outline: Go on with a bar that was cut in two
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
      Given the model Box(10, 10, 10) - Box(20, 20, 20) + Box(5, 5, 5)
      Then every backend refuses because Nothing is left
