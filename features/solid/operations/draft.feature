Feature: Draft

  Background:
    Given the shapes
      """
      block = Box(60, 40, 20)
      slab = Box(60, 40, 20)
      hole = Cylinder(d=20, h=50)
      boss = Cylinder(d=20, h=20, anchor=Anchor.BOTTOM).at(z=10)
      rounded = block.fillet(5, Edges.along(Axis.Z))
      tray = block.shell(3, open=this.top)
      """

  @DRAFT-01
  Rule: draft tilts faces, and a positive angle takes material away

    Scenario: Commands for a draft
      # ---
      # description: Checks that the program tilts the faces with its own command.
      # ---
      Given the model block.draft(5, this.side, fixed=this.bottom)
      Then SolidCraft uses solid.box, solid.draft
      And MitCAD uses box, draft

    @cad
    Scenario Outline: Measure tilted sides
      # ---
      # description: >-
      #   Tilts four sides, one side, two sides, the wall of a cylinder and that of a hole. A side
      #   that leans out makes the box larger at the top.
      # notes: >-
      #   At a height z the side has moved z*tan(5 degrees). A tilted rectangle of a x b then has an
      #   area of (a - 2*z*t)*(b - 2*z*t).
      # ---
      Given the model <model>
      Then every backend measures 1 solid
      And its volume is <volume> mm3

      Examples:
        | model                                                              | volume                                                                 |
        | block.draft(5, this.side, fixed=this.bottom)                       | 48000 - 40000*tan(pi/36) + 4/3*20**3*tan(pi/36)**2                     |
        | block.draft(-5, this.side, fixed=this.bottom)                      | 48000 + 40000*tan(pi/36) + 4/3*20**3*tan(pi/36)**2                     |
        | block.draft(5, this.right, fixed=this.bottom)                      | 48000 - 40*20**2/2*tan(pi/36)                                          |
        | block.draft(5, [this.left, this.front], fixed=this.bottom)         | 48000 - 20000*tan(pi/36) + 20**3/3*tan(pi/36)**2                       |
        | Cylinder(d=20, h=20).draft(5, this.side, fixed=this.bottom)        | pi*20/3*(10**2 + 10*(10 - 20*tan(pi/36)) + (10 - 20*tan(pi/36))**2)    |
        | (slab - hole).draft(5, hole.side, fixed=slab.top)                  | 48000 - pi*20/3*(10**2 + 10*(10 + 20*tan(pi/36)) + (10 + 20*tan(pi/36))**2) |

    @cad
    Scenario: Tilt the round corners with the sides
      # ---
      # description: >-
      #   Rounds the upright edges first. They belong to the side, so they tilt along.
      # notes: The radius of a corner gets smaller as fast as the sides lean in.
      # ---
      Given the model rounded.draft(5, this.side, fixed=this.bottom)
      Then every backend measures 1 solid
      And its volume is 48000 - 40000*tan(pi/36) + 4/3*20**3*tan(pi/36)**2 - (4 - pi)*(5**3 - (5 - 20*tan(pi/36))**3)/(3*tan(pi/36)) mm3

    Scenario Outline: Refuse a wrong draft
      # ---
      # description: Checks that each mistake is refused when the author writes it.
      # ---
      When I write <model>
      Then it is refused because "<message>"

      Examples:
        | model                                                   | message                             |
        | block.draft(0, this.side, fixed=this.bottom)            | angle must be between -90 and 90    |
        | block.draft(90, this.side, fixed=this.bottom)           | angle must be between -90 and 90    |
        | block.draft(5, "side", fixed=this.bottom)               | draft needs the faces to tilt       |
        | block.draft(5, [], fixed=this.bottom)                   | draft needs the faces to tilt       |
        | block.draft(5, this.side, fixed=this.side)              | fixed needs one flat face           |
        | block.draft(5, this.side, fixed="bottom")               | fixed needs one flat face           |
        | block.draft(5, this.top, fixed=this.bottom)             | lies the same way as the fixed face |

    @cad
    Scenario: Refuse an angle for which there is no room
      # ---
      # description: Tilts so far that the sides would meet below the top.
      # ---
      Given the model block.draft(60, this.side, fixed=this.bottom)
      Then every backend refuses because draft

    @cad
    Scenario: MitCAD cannot tilt a face that leans already
      # ---
      # description: >-
      #   Tilts the side of a tapered box, and says it when MitCAD cannot. SolidCraft makes it.
      # ---
      Given the model TaperedBox(60, 40, 20, top_length=40, top_width=20).draft(5, this.right, fixed=this.bottom)
      Then MitCAD refuses because draft

  @DRAFT-02
  Rule: Nothing changes at the fixed face, whichever way it looks

    @cad
    Scenario Outline: The fixed face keeps its size
      # ---
      # description: >-
      #   Tilts about the bottom and about the top, and also of a box that was turned. Then cuts off
      #   the half with the fixed face, so that the narrow half is left.
      # notes: >-
      #   The narrow half goes from 10*t to 20*t inside the old sides.
      # ---
      Given the model block.draft(5, this.side, fixed=<fixed>) - Box(100, 100, 10, anchor=<half>)
      Then every backend measures 1 solid
      And its volume is 24000 - 30000*tan(pi/36) + 4/3*(20**3 - 10**3)*tan(pi/36)**2 mm3

      Examples:
        | fixed       | half          |
        | this.bottom | Anchor.TOP    |
        | this.top    | Anchor.BOTTOM |

    @cad
    Scenario: Tilt a box that lies askew
      # ---
      # description: Turns the box around two axes before the draft.
      # ---
      Given the model block.copy().rotate(x=30, z=10).draft(5, this.side, fixed=this.bottom)
      Then every backend measures 1 solid
      And its volume is 48000 - 40000*tan(pi/36) + 4/3*20**3*tan(pi/36)**2 mm3

    @cad
    Scenario: Tilt a boss about the plate that it stands on
      # ---
      # description: Names the top of the plate, which is a face of another shape in the solid.
      # ---
      Given the model (block + boss).draft(3, boss.side, fixed=block.top)
      Then every backend measures 1 solid
      And its volume is 48000 + pi*20/3*(10**2 + 10*(10 - 20*tan(pi/60)) + (10 - 20*tan(pi/60))**2) mm3

    @cad
    Scenario Outline: Tilt the walls of a hollow box
      # ---
      # description: >-
      #   Tilts the outer walls and then the inner ones. Outside the walls get thinner to the top, and
      #   inside the hollow gets wider.
      # notes: The hollow is 54 x 34, and 17 deep.
      # ---
      Given the model tray.draft(3, <faces>, fixed=<fixed>)
      Then every backend measures 1 solid
      And its volume is <volume> mm3

      Examples:
        | faces            | fixed              | volume                                                                                   |
        | this.side        | this.bottom        | 48000 - 54*34*17 - 40000*tan(pi/60) + 4/3*20**3*tan(pi/60)**2                            |
        | this.inside.side | this.inside.bottom | 48000 - 54*34*17 - 88*17**2*tan(pi/60) - 4/3*17**3*tan(pi/60)**2                         |

    @cad
    Scenario: Refuse faces on both sides of the fixed face
      # ---
      # description: >-
      #   The box goes on above and below the flat foot, so it is not clear which way it should lean.
      # ---
      Given the shapes
        """
        foot = Box(80, 60, 4)
        """
      And the model (block + foot).draft(5, block.side, fixed=foot.top)
      Then every backend refuses because on both sides of the fixed face

  @DRAFT-03
  Rule: A face that runs on smoothly into one that stays is refused
    # ---
    # notes: >-
    #   MitCAD can leave out the round edge without an error, or refuse the draft, and SolidCraft
    #   makes it. So CBF refuses it in both.
    # probes: [PROBE-DRAFT-01, PROBE-DRAFT-02]
    # ---

    @cad
    Scenario Outline: Refuse to tilt beside a round edge
      # ---
      # description: >-
      #   Rounds the rim before the draft, or tilts flat sides without the round corners between them.
      # ---
      Given the model <model>
      Then every backend refuses because runs on smoothly

      Examples:
        | model                                                                             |
        | block.fillet(2, Edges.around(this.top)).draft(5, this.side, fixed=this.bottom)    |
        | rounded.draft(5, [this.left, this.right], fixed=this.bottom)                      |

    @cad
    Scenario: Cut off the rim before the draft
      # ---
      # description: A chamfer has an angle with the sides, so it may be there already.
      # ---
      Given the model block.chamfer(2, Edges.around(this.top)).draft(5, this.side, fixed=this.bottom)
      Then every backend measures 1 solid
      And it lies between [-30, -20, -10] and [30, 20, 10]

    @cad
    Scenario: Cut off the rim after the draft
      # ---
      # description: Chooses the edges of the top as always. The faces keep their names.
      # notes: The program measures the chamfer along both faces.
      # ---
      Given the model block.draft(5, this.right, fixed=this.bottom).chamfer(1, Edges.between(this.left, this.top))
      Then every backend measures 1 solid
      And its volume is 48000 - 40*20**2/2*tan(pi/36) - 40/2 mm3

  @DRAFT-04
  Rule: A tilted face has no known place, and the other faces keep theirs

    @cad
    Scenario: Drill in a face that did not tilt
      # ---
      # description: Tilts only the right side, and drills in the left one.
      # ---
      Given the model block.draft(5, this.right, fixed=this.bottom).hole(this.left, d=4, depth=5)
      Then every backend measures 1 solid
      And its volume is 48000 - 40*20**2/2*tan(pi/36) - pi*2**2*5 mm3

    @cad
    Scenario: Tilt a face that an own shape keeps
      # ---
      # description: Tilts the post of a shape of the author, about the plate that it stands on.
      # ---
      Given the class
        """
        class Post(Solid):
            size: float = 60

            def build(self):
                plate = Box(self.size, 40, 20)
                post = Cylinder(d=20, h=20, anchor=Anchor.BOTTOM).at(z=10)
                self.top, self.right, self.post = plate.top, plate.right, post.side
                return plate + post
        """
      And the model Post().draft(3, this.post, fixed=this.top).hole(this.right, d=4, depth=5)
      Then every backend measures 1 solid
      And its volume is 48000 + pi*20/3*(10**2 + 10*(10 - 20*tan(pi/60)) + (10 - 20*tan(pi/60))**2) - pi*2**2*5 mm3

    Scenario Outline: Refuse to work on a tilted face
      # ---
      # description: Checks a hole in a tilted face, and a second draft about one.
      # ---
      Given the shapes
        """
        leaning = block.draft(5, this.side, fixed=this.bottom)
        """
      When I write <model>
      Then it is refused because "<message>"

      Examples:
        | model                                            | message                   |
        | leaning.hole(this.right, d=4, depth=5)           | hole needs one flat face  |
        | leaning.draft(5, this.front, fixed=this.right)   | fixed needs one flat face |
        | leaning.mirror(this.right)                       | flat face                 |
