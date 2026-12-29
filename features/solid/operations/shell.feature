Feature: Shell

  Background:
    Given the shapes
      """
      block = Box(90, 60, 30)
      tray = block.shell(2, open=this.top)
      rounded = block.fillet(5, Edges.along(Axis.Z))
      case = rounded.shell(2, open=this.top)
      first = Box(20, 20, 10)
      second = Box(20, 20, 10).at(x=20)
      """

  @SHELL-01
  Rule: shell leaves walls of one thickness, inside the old faces

    Scenario Outline: Commands for a shell
      # ---
      # description: Checks that the program makes the solid hollow with its own command.
      # ---
      Given the model block.shell(2, open=[this.top, this.front])
      Then SolidCraft uses solid.box, solid.shell
      And MitCAD uses box, shell

    @cad
    Scenario Outline: Measure hollow solids
      # ---
      # description: >-
      #   Hollows a box, a box with round corners, a cylinder and an extrude. The outer size stays
      #   the same.
      # notes: >-
      #   The volume is that of the whole solid, minus the space inside. A round corner of 5 outside
      #   becomes one of 3 inside a wall of 2.
      # ---
      Given the model <model>
      Then every backend measures 1 solid
      And it lies between <minimum> and <maximum>
      And its volume is <volume> mm3

      Examples:
        | model                                    | minimum         | maximum        | volume                                                      |
        | tray                                     | [-45, -30, -15] | [45, 30, 15]   | 90*60*30 - 86*56*28                                         |
        | block.shell(2)                           | [-45, -30, -15] | [45, 30, 15]   | 90*60*30 - 86*56*26                                         |
        | block.shell(2, open=[this.top, this.front]) | [-45, -30, -15] | [45, 30, 15] | 90*60*30 - 86*58*28                                        |
        | case                                     | [-45, -30, -15] | [45, 30, 15]   | (5400 - (4 - pi)*25)*30 - (86*56 - (4 - pi)*9)*28           |
        | Cylinder(d=40, h=30).shell(2, open=this.top) | [-20, -20, -15] | [20, 20, 15] | pi*(20**2*30 - 18**2*28)                                   |
        | Box(90, 60, 30, anchor=Anchor.BOTTOM).rotate(x=90).shell(2, open=this.top) | [-45, -30, -30] | [45, 0, 30] | 90*60*30 - 86*56*28 |

    @cad
    Scenario: A hole that is there already gets a wall
      # ---
      # description: Hollows a box with a hole through its floor and its open top.
      # ---
      Given the model block.hole(this.top, d=10).shell(2, open=this.top)
      Then every backend measures 1 solid
      And its volume is 90*60*30 - 86*56*28 + pi*(7**2*28 - 5**2*30) mm3

    @cad
    Scenario: Refuse a wall that leaves no room
      # ---
      # description: Asks for walls of half the width, so that nothing would be hollow.
      # ---
      Given the model block.shell(30, open=this.top)
      Then every backend refuses because shell

    Scenario Outline: Refuse a wrong shell
      # ---
      # description: Checks that each mistake is refused when the author writes it.
      # ---
      When I write <model>
      Then it is refused because "<message>"

      Examples:
        | model                          | message                        |
        | block.shell(0)                 | thickness must be greater than 0 |
        | block.shell(2, open="top")     | open needs a face              |
        | block.shell(2, open=[this.top, None]) | open needs a face       |
        | tray.shell(1)                  | hollow already                 |
        | tray.move(x=5).shell(1)        | hollow already                 |

  @SHELL-02
  Rule: open takes away the faces that the author names

    @cad
    Scenario: Open all sides of a box with round corners
      # ---
      # description: >-
      #   Opens the side, which has the round corners too. Only a floor and a ceiling are left, that
      #   do not touch each other.
      # ---
      Given the model rounded.shell(2, open=this.side)
      Then the total volume in every backend is 2*2*(5400 - (4 - pi)*25) mm3

    @cad
    Scenario Outline: Open a face that became one with another
      # ---
      # description: >-
      #   Joins two boxes side by side, so that their tops are one face. Either name opens it.
      # ---
      Given the model (first + second).shell(2, open=<box>.top)
      Then every backend measures 1 solid
      And its volume is 40*20*10 - 36*16*8 mm3

      Examples:
        | box    |
        | first  |
        | second |

    @cad
    Scenario: Refuse to open a face that is gone
      # ---
      # description: Cuts off the whole top first.
      # ---
      Given the model (block - Box(100, 70, 4).at(z=14)).shell(2, open=block.top)
      Then every backend refuses because Nothing is left of the top of this Box

    @cad
    Scenario: Open a shape that is not in the solid
      # ---
      # description: Names the top of another box.
      # ---
      Given the model block.shell(2, open=first.top)
      Then every backend refuses because that is not in this solid

  @SHELL-03
  Rule: inside gives the faces of the hollow

    @cad
    Scenario Outline: Cut off an edge of the hollow
      # ---
      # description: >-
      #   Chooses the inner rim, the outer rim and both, and the edges around the floor.
      # notes: >-
      #   A chamfer of 0.5 takes away 0.125 mm2. Along the outer rim it takes less in the corners,
      #   and along the inner rim more. Around the floor it adds material.
      # ---
      Given the model tray.chamfer(0.5, <edges>)
      Then every backend measures 1 solid
      And its volume is 27152 <change> mm3

      Examples:
        | edges                                       | change                             |
        | Edges.between(this.inside.side, this.top)   | - (284*0.125 + 4*0.5**3/3)         |
        | Edges.between(this.side, this.top)          | - (300*0.125 - 4*0.5**3/3)         |
        | Edges.around(this.top)                      | - 584*0.125                        |
        | Edges.around(this.inside.bottom)            | + 284*0.125 - 4*0.5**3/3           |

    @cad
    Scenario: The round corners belong to the side inside
      # ---
      # description: >-
      #   Rounds the corners before shell. The side inside then has round corners too, so the whole
      #   inner rim is chosen.
      # ---
      Given the model case.chamfer(0.5, Edges.between(this.inside.side, this.top))
      Then every backend measures 1 solid
      And its volume is (5400 - (4 - pi)*25)*30 - (86*56 - (4 - pi)*9)*28 - 260*0.125 - 2*pi*0.125*(3 + 1/6) mm3

    @cad
    Scenario Outline: Drill from inside
      # ---
      # description: >-
      #   Drills through one wall, from the face behind it. In the floor, x and y are as you see them
      #   from above. It must also work after the tray was turned or mirrored.
      # ---
      Given the model <tray>.hole(this.inside.<face>, d=4, at=(20, 10))
      Then every backend measures 1 solid
      And its volume is 27152 - pi*2**2*2 mm3

      Examples:
        | tray                     | face   |
        | tray                     | bottom |
        | tray                     | front  |
        | tray.copy().rotate(x=30) | bottom |
        | tray.mirror(this.left)   | bottom |

    @cad
    Scenario: Draw on the floor
      # ---
      # description: >-
      #   Puts a post on the floor, to the right and to the back. It goes up from there.
      # ---
      Given the sketch on tray.inside.bottom
        """
        Circle(d=6).at(30, 15)
        """
      And the model sketch.extrude(8)
      Then every backend measures 1 solid
      And it lies between [27, 12, -13] and [33, 18, -5]

    Scenario Outline: Refuse an inside that is not there
      # ---
      # description: Checks a solid that is not hollow, an open side and a combined solid.
      # ---
      When I write <model>
      Then it is refused because "<message>"

      Examples:
        | model                                                         | message                                   |
        | block.hole(this.inside.bottom, d=3)                           | it is not hollow                          |
        | tray.hole(this.inside.top, d=3)                               | The top of this Box is open               |
        | block.shell(2, open=this.side).hole(this.inside.left, d=3)    | The left of this Box is open              |
        | (first + second).fillet(1, Edges.around(this.inside.bottom))  | A combined solid has no inside of its own |

  @SHELL-04
  Rule: An edge that would break through the wall is refused
    # ---
    # notes: >-
    #   MitCAD makes a solid that crosses itself, and gives no error. So CBF measures it.
    # probes: [PROBE-SHELL-04]
    # ---

    @cad
    Scenario Outline: Refuse to break through the wall
      # ---
      # description: >-
      #   Rounds or cuts off the lower edges so far that the corner of the hollow is reached. From the
      #   outer corner to that of the hollow is 2*2**0.5 mm.
      # ---
      Given the model tray.<finish>
      Then every backend refuses because <reason>

      Examples:
        | finish                                 | reason        |
        | fillet(8, Edges.around(this.bottom))   | break         |
        | chamfer(5, Edges.around(this.bottom))  | break         |

    @cad
    Scenario Outline: Allow an edge that leaves some wall
      # ---
      # description: >-
      #   Goes just less far, and rounds the outer rim over its whole width, where the round may touch
      #   the hollow.
      # ---
      Given the model <model>
      Then every backend measures 1 solid
      And its volume is <volume> mm3

      Examples:
        | model                                                | volume                                                          |
        | tray.chamfer(3.9, Edges.around(this.bottom))         | 27152 - 300*3.9**2/2 + 4*3.9**3/3                               |
        | tray.fillet(2, Edges.between(this.side, this.top))   | 27152 - (1 - pi/4)*4*300 + 4*2**3*(5/3 - pi/2)                  |
