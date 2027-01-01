Feature: Define a step first

  @STEP-01
  Rule: + adds a Hole, a Fillet or a Chamfer as a step

    Scenario Outline: A definition is the same as the method
      # ---
      # description: >-
      #   Checks that plate + Hole(...) gives exactly the model that plate.hole(...) gives, so an
      #   author can use either.
      # ---
      Given the shapes
        """
        plate = Box(60, 40, 10)
        upright = Edges.along(Axis.Z)
        """
      When I write <step>
      Then it is the same model as <method>

      Examples:
        | step                                                   | method                                             |
        | plate + Hole(this.top, d=5, at=(10, 0), depth=6)       | plate.hole(this.top, d=5, at=(10, 0), depth=6)     |
        | plate + Hole(this.top, Thread("M6"))                   | plate.hole(this.top, Thread("M6"))                 |
        | plate + Fillet(3, upright)                             | plate.fillet(3, upright)                           |
        | plate + Chamfer(2, upright, tangent_chain=True)        | plate.chamfer(2, upright, tangent_chain=True)      |

    @cad
    Scenario: One hole in two plates
      # ---
      # description: >-
      #   Uses one definition in plates of another thickness. this is the plate that gets the hole, so
      #   it goes through both.
      # ---
      Given the shapes
        """
        hole = Hole(this.top, d=8, at=(10, 0))
        thin = Box(60, 40, 5) + hole
        thick = Box(60, 40, 20).at(y=50) + hole
        """
      And the model thin + thick
      Then every backend measures 1 solid
      And its volume is 60*40*25 - pi*4**2*25 mm3

  @STEP-02
  Rule: A step needs a solid, and is there only once

    Scenario Outline: Refuse a step at a wrong place
      # ---
      # description: >-
      #   Checks that the message says what to write, for a step that is cut away, a step without a
      #   solid, and the same definition twice.
      # ---
      Given the shapes
        """
        plate = Box(60, 40, 10)
        hole = Hole(this.top, d=5)
        rim = Chamfer(1, Edges.around(this.top))
        """
      When I write <text>
      Then it is refused because "<message>"

      Examples:
        | text                | message                                     |
        | plate - hole        | you add it with +, as in plate + hole       |
        | hole + rim          | needs a solid before it, as in plate + hole |
        | plate + hole + hole | Make a second Hole                          |
        | plate + rim + rim   | Make a second Chamfer                       |

  @STEP-03
  Rule: side of a Hole is its wall, to choose edges with

    @cad
    Scenario Outline: Cut off the rim of a hole
      # ---
      # description: >-
      #   Chooses a rim at the top or at the bottom, also of several holes, of a copy, and after the
      #   plate moved or was mirrored. With a countersink the rim at the top is that of the cone.
      # notes: >-
      #   A chamfer of 1 mm on a hole with radius r takes away pi*(((r+1)**3 - r**3)/3 - r**2) more.
      #   That is 1/3 + r times pi.
      # probes: [PROBE-HOLE-02, PROBE-HOLE-05]
      # ---
      Given the shapes
        """
        plate = Box(100, 40, 10)
        hole = Hole(this.top, d=8, at=(-30, 0))
        two = Hole(this.top, d=8, at=[(-30, 0), (30, 0)])
        sunk = Hole(this.top, d=8, at=(-30, 0), head=Countersink(12))
        top = Edges.between(this.top, hole.side)
        bottom = Edges.between(this.bottom, hole.side)
        """
      And the model <model>
      Then every backend measures 1 solid
      And its volume is 40000 - (<removed>) mm3

      Examples:
        | model                                                                     | removed                        |
        | plate + hole + Chamfer(1, top)                                            | pi*160 + pi*(4 + 1/3)          |
        | plate + hole + Chamfer(1, top, bottom)                                    | pi*160 + 2*pi*(4 + 1/3)        |
        | plate + two + Chamfer(1, Edges.between(this.top, two.side))               | 2*(pi*160 + pi*(4 + 1/3))      |
        | plate + sunk + Chamfer(1, Edges.between(this.bottom, sunk.side))          | pi*160 + pi*56/3 + pi*(4 + 1/3) |
        | (plate + hole).copy().at(x=90).rotate(z=90) + Chamfer(1, bottom)          | pi*160 + pi*(4 + 1/3)          |
        | (plate + hole).mirror(Plane.YZ) + Chamfer(1, bottom)                      | pi*160 + pi*(4 + 1/3)          |

    Scenario: Refuse the side of a hole that is not there
      # ---
      # description: Checks the message when the hole was not added to this solid yet.
      # ---
      Given the shapes
        """
        plate = Box(60, 40, 10)
        hole = Hole(this.top, d=5)
        """
      When I write plate + Chamfer(1, Edges.between(this.top, hole.side))
      Then it is refused because "Add the hole first, as in plate + hole"
