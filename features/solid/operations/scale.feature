Feature: Scale

  Background:
    Given the shapes
      """
      block = Box(60, 40, 20)
      pin = Cylinder(d=20, h=20)
      left = Box(20, 20, 10)
      right = Box(20, 20, 10).at(x=20)
      """

  @SCALE-01
  Rule: scale multiplies every size, and the origin of the solid stays where it is

    Scenario Outline: Commands for a scale
      # ---
      # description: >-
      #   Checks that the program scales with its own command, and that a move or a quarter turn
      #   needs no command of its own.
      # ---
      Given the model <model>
      Then SolidCraft uses <solidcraft>
      And MitCAD uses <mitcad>

      Examples:
        | model                                     | solidcraft                  | mitcad          |
        | block.scale(2)                            | solid.box, solid.scale      | box, scale      |
        | pin.scale(2).rotate(x=30).move(x=5)       | solid.cylinder, solid.scale | cylinder, scale |
        | pin.scale(x=2).rotate(x=90).move(x=5)     | solid.cylinder, solid.scale | cylinder, scale |

    @cad
    Scenario Outline: Measure a scaled solid
      # ---
      # description: >-
      #   Scales a box, one that was moved, and one that stands on its origin. Then a solid of more
      #   shapes, a sphere that becomes an ellipsoid, and a solid of two boxes that do not touch.
      # notes: The volume is multiplied by the factors of the three axes.
      # ---
      Given the model <model>
      Then the total volume in every backend is <volume> mm3
      And it lies between <minimum> and <maximum>

      Examples:
        | model                                           | volume           | minimum         | maximum       |
        | block.scale(2)                                  | 8*48000          | [-60, -40, -20] | [60, 40, 20]  |
        | block.scale(0.5)                                | 48000/8          | [-15, -10, -5]  | [15, 10, 5]   |
        | block.at(x=30).scale(2)                         | 8*48000          | [-30, -40, -20] | [90, 40, 20]  |
        | Box(60, 40, 20, anchor=Anchor.BOTTOM).scale(2)  | 8*48000          | [-60, -40, 0]   | [60, 40, 40]  |
        | (block - pin).scale(1.5)                        | 1.5**3*(48000 - 2000*pi) | [-45, -30, -15] | [45, 30, 15] |
        | Sphere(d=20).scale(x=2, z=0.5)                  | 4000/3*pi        | [-20, -10, -5]  | [20, 10, 5]   |
        | (left + right.at(x=40)).scale(2)                | 8*8000           | [-20, -20, -10] | [100, 20, 10] |

    Scenario Outline: Refuse a wrong scale
      # ---
      # description: Checks that each mistake is refused when the author writes it.
      # ---
      When I write <model>
      Then it is refused because "<message>"

      Examples:
        | model                 | message                          |
        | block.scale(0)        | factor must be greater than 0    |
        | block.scale(-1)       | factor must be greater than 0    |
        | block.scale(x=0)      | x must be greater than 0         |
        | block.scale("2")      | factor must be a number          |
        | block.scale()         | scale needs one factor           |
        | block.scale(2, x=3)   | scale needs one factor           |

  @SCALE-02
  Rule: x, y and z are the axes of the model at that moment

    @cad
    Scenario Outline: Turn before and after
      # ---
      # description: >-
      #   A box that is scaled and then turned stays a box. When it is turned first, it gets
      #   slanted. Checks turns of 90 and of 30 degrees.
      # notes: >-
      #   Turned by 30 degrees, a box of a x b reaches a/2*cos(30) + b/2*sin(30) along X.
      # ---
      Given the model <model>
      Then every backend measures 1 solid
      And its volume is 96000 mm3
      And it lies between <minimum> and <maximum>

      Examples:
        | model                              | minimum                                        | maximum                                      |
        | block.scale(x=2).rotate(z=90)      | [-20, -60, -10]                                | [20, 60, 10]                                 |
        | block.rotate(z=90).scale(x=2)      | [-40, -30, -10]                                | [40, 30, 10]                                 |
        | block.scale(x=2).rotate(z=30)      | [-61.96152422706632, -47.32050807568877, -10]  | [61.96152422706632, 47.32050807568877, 10]   |
        | block.rotate(z=30).scale(x=2)      | [-71.96152422706632, -32.32050807568877, -10]  | [71.96152422706632, 32.32050807568877, 10]   |

    Scenario: A turn that is not a quarter needs a move
      # ---
      # description: >-
      #   Checks that the solid is made straight, scaled, and then turned. Both programs only scale
      #   along the axes.
      # ---
      Given the model block.scale(x=2).rotate(z=30)
      Then SolidCraft uses solid.box, solid.scale, solid.move
      And MitCAD uses box, scale, move

    @cad
    Scenario: Scale and turn more than once
      # ---
      # description: Checks that every scale follows the axes at its own moment.
      # ---
      Given the model block.scale(x=2).rotate(z=30).scale(y=2).rotate(x=20).move(z=5)
      Then every backend measures 1 solid
      And its volume is 4*48000 mm3

  @SCALE-03
  Rule: The faces keep their names, and lie where they are after the scale

    @cad
    Scenario Outline: Work on a scaled solid
      # ---
      # description: >-
      #   Rounds edges, also where two boxes became one face, and drills in faces that moved, that are
      #   slanted, or that are inside a hollow box. A pattern and a mirror image work as well.
      # notes: >-
      #   A round of radius 1 along a length l takes (1 - pi/4)*l away. The hollow box has walls of 4
      #   beside x, 2 beside y, and a bottom of 6.
      # ---
      Given the model <model>
      Then every backend measures 1 solid
      And its volume is <volume> mm3

      Examples:
        | model                                                                               | volume                              |
        | block.scale(x=2).fillet(1, Edges.between(this.top, this.right))                     | 96000 - (1 - pi/4)*40               |
        | block.scale(x=2).rotate(z=30).fillet(1, Edges.between(this.top, this.right))        | 96000 - (1 - pi/4)*40               |
        | (left + right).scale(2).fillet(1, Edges.between(right.top, right.right))            | 64000 - (1 - pi/4)*40               |
        | (left + right).scale(x=2).rotate(z=30).fillet(1, Edges.between(right.top, right.right)) | 16000 - (1 - pi/4)*20           |
        | block.scale(2).hole(this.right, d=4, at=(10, 5), depth=5)                           | 8*48000 - pi*2**2*5                 |
        | block.rotate(z=30).scale(x=2).hole(this.right, d=4, at=(3, 2), depth=5)             | 96000 - pi*2**2*5                   |
        | block.shell(2, open=this.top).scale(x=2, z=3).hole(this.inside.bottom, d=4)         | 6*(48000 - 56*36*18) - pi*2**2*6    |
        | block.scale(x=2).mirror(Plane.YZ).fillet(1, Edges.between(this.top, this.right))    | 96000 - (1 - pi/4)*40               |

    @cad
    Scenario: Round every copy of a scaled solid
      # ---
      # description: Repeats a scaled box that was turned, and rounds an edge of each copy.
      # ---
      Given the model Box(10, 5, 4).scale(x=2).rotate(z=30).pattern(Linear(3, y=20)).fillet(1, Edges.between(this.top, this.right))
      Then the total volume in every backend is 3*(400 - (1 - pi/4)*5) mm3

    @cad
    Scenario: A shape and its scaled copy are two shapes
      # ---
      # description: >-
      #   Cuts a smaller copy out of a cylinder, at the same place, and drills in the top of the
      #   large one. The small one does not reach it.
      # ---
      Given the model (pin - pin.scale(0.5)).hole(pin.top, d=4, at=(7, 0), depth=5)
      Then every backend measures 1 solid
      And its volume is 2000*pi - 250*pi - pi*2**2*5 mm3

    @cad
    Scenario: A shape that was not scaled is not in the solid
      # ---
      # description: Checks that the box before the scale is not taken for the one after it.
      # ---
      Given the model block.scale(2).fillet(1, Edges.around(block.top))
      Then every backend refuses because names a shape that is not in this solid
