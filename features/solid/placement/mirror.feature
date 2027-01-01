Feature: Mirror

  @MIRROR-01
  Rule: mirror gives the image of a solid as a second solid

    Scenario: Commands for only the image
      # ---
      # description: >-
      #   Checks that both programs make the image with their own mirror command, and that the first
      #   body does not stay behind in the design.
      # ---
      Given the model Box(2, 2, 2).at(x=5).mirror(Plane.YZ)
      Then SolidCraft receives
        """
        solid.box: {length: 2, width: 2, height: 2, corner: [4, -1, -1], operation: new, body_name: Body1}
        solid.mirror: {plane: {origin: [0, 0, 0], normal: [1, 0, 0]}, bodies: [Body1], body_names: [Body2]}
        solid.remove: {bodies: [Body1]}
        """
      And MitCAD receives
        """
        F1: {type: box, corner: [-1, -1], length: 2, width: 2, height: 2, symmetric: false, operation: new_body, participants: [],
             plane: {origin: [5, 0, -1], normal: [0, 0, 1], x_axis: [1, 0, 0]}}
        F2: {type: mirror, objects: {type: bodies, bodies: [F1.b0]}, plane: {origin: [0, 0, 0], normal: [1, 0, 0]}, combine: false}
        F3: {type: remove_body, bodies: [F1.b0]}
        """

    @cad
    Scenario Outline: Measure the image of a plate with a bite out of one corner
      # ---
      # description: >-
      #   Puts a block that fits exactly in the bite of the image. The full plate only comes back
      #   when the image is a real mirror image, and not a turned copy.
      # ---
      Given the shapes
        """
        plate = Box(20, 10, 4).at(x=10, y=5) - Box(6, 6, 9).at(x=17, y=3)
        bite = Box(6, 6, 4)
        """
      And the model plate.mirror(<plane>) + bite.at(<place>)
      Then every backend measures 1 solid
      And it lies between <minimum> and <maximum>
      And its volume is 20*10*4 mm3

      Examples:
        | plane                | place             | minimum       | maximum      |
        | Plane.YZ             | x=-17, y=3        | [-20, 0, -2]  | [0, 10, 2]   |
        | Plane.XZ             | x=17, y=-3        | [0, -10, -2]  | [20, 0, 2]   |
        | Plane.XY.offset(5)   | x=17, y=3, z=10   | [0, 0, 8]     | [20, 10, 12] |
        | Box(50, 9, 9).left   | x=-67, y=3        | [-70, 0, -2]  | [-50, 10, 2] |

    @cad
    Scenario: Mirror about a slanted face
      # ---
      # description: >-
      #   Uses a side of a block that was turned 45 degrees. That side is 5 mm from the origin, so the
      #   middle of the image is at 5*sqrt(2) and 5*sqrt(2) - 20.
      # ---
      Given the model Box(10, 10, 10).at(x=20).mirror(Box(10, 10, 10).rotate(z=45).right)
      Then every backend measures 1 solid
      And it lies between [2.0710678118654755, -17.928932188134524, -5] and [12.071067811865476, -7.928932188134524, 5]

    @cad
    Scenario Outline: Place an image, and mirror it back
      # ---
      # description: >-
      #   Checks that the origin is mirrored too, so at puts the middle of the image somewhere, and
      #   that the image of an image is the shape again.
      # ---
      Given the model Box(4, 6, 8).at(x=20).mirror(Plane.YZ).<next>
      Then every backend measures 1 solid
      And it lies between <minimum> and <maximum>

      Examples:
        | next                   | minimum       | maximum      |
        | at(x=1)                | [-1, -3, -4]  | [3, 3, 4]    |
        | rotate(z=90)           | [-23, -2, -4] | [-17, 2, 4]  |
        | mirror(Plane.YZ)       | [18, -3, -4]  | [22, 3, 4]   |

    Scenario Outline: Refuse something that is no mirror
      # ---
      # description: >-
      #   Checks that a direction, a round face and a face that is at more than one place give a
      #   message when the author writes them.
      # ---
      When I write Box(9, 9, 9).mirror(<plane>)
      Then it is refused because "mirror needs a plane"

      Examples:
        | plane                                       |
        | Axis.X                                      |
        | Cylinder(d=8, h=9).side                     |
        | Box(1, 1, 1).pattern(Linear(3, x=5)).left   |

  @MIRROR-02
  Rule: A solid that is used together with its image is made once

    Scenario Outline: Commands for a solid and its image
      # ---
      # description: >-
      #   Checks that the program mirrors what is there already, and that nothing is removed. That is
      #   how you would do it in CAD. What is cut or joined is one step, and the mirror repeats that.
      # ---
      Given the shapes
        """
        post = Box(4, 4, 9).at(x=9)
        hole = Cylinder(d=2, h=9).at(x=5)
        """
      And the model <model>
      Then SolidCraft uses <solidcraft>
      And MitCAD uses <mitcad>

      Examples:
        | model                                                       | solidcraft                                                 | mitcad                              |
        | post + post.mirror(Plane.YZ)                                | solid.box, solid.mirror, solid.combine                     | box, mirror, combine                |
        | Box(20, 20, 2) - hole - hole.mirror(Plane.YZ)               | solid.box, solid.cylinder, solid.mirror                    | box, cylinder, mirror               |
        | Box(20, 20, 2) + post + post.mirror(Plane.YZ)               | solid.box, solid.box, solid.mirror                         | box, box, mirror                    |

    @cad
    Scenario Outline: Measure solids together with their image
      # ---
      # description: >-
      #   Checks halves that touch, are loose, or lie over each other, a quarter that is mirrored
      #   twice, and a half that is placed afterwards.
      # ---
      Given the shapes
        """
        half = Box(10, 20, 4).at(x=5)
        quarter = Box(10, 10, 4).at(x=5, y=5) - Box(2, 2, 9).at(x=5, y=5)
        two = quarter + quarter.mirror(Plane.YZ)
        """
      And the model <model>
      Then every backend measures 1 solid
      And it lies between <minimum> and <maximum>
      And its volume is <volume> mm3

      Examples:
        | model                                                 | minimum         | maximum       | volume         |
        | half + half.mirror(Plane.YZ)                          | [-10, -10, -2]  | [10, 10, 2]   | 1600           |
        | half + half.mirror(Plane.YZ.offset(-5))               | [-20, -10, -2]  | [10, 10, 2]   | 1600           |
        | half + half.mirror(Plane.YZ.offset(5))                | [0, -10, -2]    | [10, 10, 2]   | 800            |
        | half.mirror(half.right) + half                        | [0, -10, -2]    | [20, 10, 2]   | 1600           |
        | two + two.mirror(Plane.XZ)                            | [-10, -10, -2]  | [10, 10, 2]   | 4*(400 - 16)   |
        | (half + half.mirror(half.left)).move(z=5).rotate(x=90) | [-10, -2, -5]   | [10, 2, 15]   | 1600           |

    @cad
    Scenario Outline: Cut with a hole and its image
      # ---
      # description: >-
      #   Cuts with one hole, with a pattern of holes, and with only the image of a hole.
      # ---
      Given the shapes
        """
        plate = Box(60, 40, 10)
        hole = Cylinder(d=8, h=20).at(x=15)
        row = hole.pattern(Linear(3, y=12, centered=True))
        """
      And the model plate - <tool>
      Then every backend measures 1 solid
      And its volume is 24000 - <holes>*pi*4**2*10 mm3

      Examples:
        | tool                                    | holes |
        | hole - hole.mirror(Plane.YZ)            | 2     |
        | (hole + hole.mirror(Plane.YZ))          | 2     |
        | row - row.mirror(Plane.YZ)              | 6     |
        | hole.mirror(Plane.YZ)                   | 1     |

    @cad
    Scenario Outline: Choose edges of the image
      # ---
      # description: >-
      #   Cuts off the rim of one of the two holes, and of all holes of a mirrored row. A chamfer of
      #   1 mm makes a cone of a hole with radius 4, and takes away pi*(61/3 - 16) mm3 more.
      # ---
      Given the shapes
        """
        plate = Box(60, 40, 10)
        hole = Cylinder(d=8, h=20).at(x=15)
        image = hole.mirror(Plane.YZ)
        row = hole.pattern(Linear(3, y=12, centered=True))
        rows = row.mirror(Plane.YZ)
        """
      And the model (plate - <tool>).chamfer(1, Edges.between(plate.top, <chosen>.side))
      Then every backend measures 1 solid
      And its volume is 24000 - <holes>*pi*4**2*10 - <rims>*pi*(61/3 - 16) mm3

      Examples:
        | tool         | chosen | holes | rims |
        | hole - image | image  | 2     | 1    |
        | hole - image | hole   | 2     | 1    |
        | image        | image  | 1     | 1    |
        | row - rows   | rows   | 6     | 3    |

    @cad
    Scenario: Finish a half before you mirror it
      # ---
      # description: >-
      #   Rounds the outer corners of a half first, and then cuts off the whole upper rim of the image.
      #   The round corners of the image count as its side. The image does not touch the half, so only
      #   the image must change.
      # notes: >-
      #   The rim has 52 mm of lines, two sharp corners and two arcs of radius 2. A chamfer of 1 mm
      #   takes away 0.5 mm2 along the lines. That counts 1/3 mm3 twice at a sharp corner. Half a turn
      #   around the arcs takes away pi*(2 - 1/3)*0.5 mm3.
      # ---
      Given the shapes
        """
        block = Box(10, 20, 4).at(x=5)
        half = block.fillet(2, Edges.between(block.right, block.front), Edges.between(block.right, block.back))
        image = half.mirror(Plane.YZ.offset(-5))
        """
      And the model (half + image).chamfer(1, Edges.between(image.top, image.side))
      Then every backend measures 1 solid
      And its volume is 8*(200 - 2*(4 - pi)) - 52*0.5 + 2/3 - pi*(2 - 1/3)*0.5 mm3

  @MIRROR-04
  Rule: You can draw on a face of an image

    @cad
    Scenario Outline: Draw on an image
      # ---
      # description: >-
      #   Draws a small square to the upper right of the middle, and makes a block of it. Seen from
      #   outside, right is right and up is up, as on every other face, so the drawing itself is
      #   never mirrored.
      # ---
      Given the sketch on Box(20, 10, 8).at(x=20).mirror(<plane>).<face>
        """
        Rectangle(2, 2).at(x=3, y=1)
        """
      And the model sketch.extrude(5)
      Then every backend measures 1 solid
      And it lies between <minimum> and <maximum>

      Examples:
        | plane     | face  | minimum         | maximum        |
        | Plane.YZ  | right | [-35, -4, 0]    | [-30, -2, 2]   |
        | Plane.YZ  | front | [-18, -10, 0]   | [-16, -5, 2]   |
        | Plane.XY  | top   | [22, -2, -9]    | [24, 0, -4]    |
        | Plane.XY  | front | [22, -10, 0]    | [24, -5, 2]    |

  @MIRROR-05
  Rule: mirror with steps and a plane puts those steps on the other side too

    Scenario: Commands for a hole with its rim on both sides
      # ---
      # description: >-
      #   Checks that the program mirrors the steps, as you would do it yourself, and not a body.
      # ---
      Given the shapes
        """
        plate = Box(60, 40, 10)
        hole = Hole(this.top, d=5, at=(15, 0))
        rim = Chamfer(1, Edges.between(this.top, hole.side))
        """
      And the model (plate + hole + rim).mirror([hole, rim], Plane.YZ)
      Then SolidCraft uses solid.box, sketch.create, sketch.point, sketch.finish, solid.hole, solid.chamfer, solid.mirror
      And MitCAD uses box, sketch, hole, chamfer, mirror

    @cad
    Scenario Outline: Measure steps on both sides
      # ---
      # description: >-
      #   Mirrors a cut, a join, a hole with its rim, and a row of holes, and steps of a solid whose
      #   own faces are the mirror.
      # ---
      Given the shapes
        """
        plate = Box(100, 40, 10)
        slot = Box(8, 20, 20).at(x=30)
        post = Box(8, 20, 20, anchor=Anchor.BOTTOM).at(x=30)
        hole = Hole(this.top, d=8, at=(-40, 0), head=Countersink(12))
        rim = Chamfer(1, Edges.between(this.bottom, hole.side))
        screwed = plate + hole + rim
        row = screwed.pattern([hole, rim], Linear(3, x=15))
        """
      And the model <model>
      Then every backend measures 1 solid
      And its volume is <volume> mm3

      Examples:
        | model                                       | volume                               |
        | (plate - slot).mirror(slot, Plane.YZ)       | 40000 - 2*1600                       |
        | (plate + post).mirror(post, Plane.YZ)       | 40000 + 2*8*20*15                    |
        | screwed.mirror([hole, rim], Plane.YZ)       | 40000 - 2*pi*(160 + 56/3 + 4 + 1/3) |
        | screwed.mirror([rim, hole], Plane.YZ)       | 40000 - 2*pi*(160 + 56/3 + 4 + 1/3) |
        | row.mirror(row, Plane.YZ)                   | 40000 - 6*pi*(160 + 56/3 + 4 + 1/3) |

    @cad
    Scenario: A clevis that changes its size
      # ---
      # description: >-
      #   Joins an ear and a boss, cuts a bore through both, and mirrors the three steps. Then the
      #   thickness of the ear changes, and the other side must follow.
      # ---
      When I load a file with
        """
        from cbf import Anchor, Axis, Box, Cylinder, Parameter, Plane
        thick = Parameter(8)
        plate = Box(62, 46, 6, anchor=Anchor.TOP)
        ear = Box(thick, 30, 31, anchor=Anchor.BOTTOM).at(x=20)
        boss = Cylinder(d=16, h=7, axis=Axis.X, anchor=Anchor.LEFT).at(x=20 + thick / 2, z=18)
        bore = Cylinder(d=8, h=40, axis=Axis.X, anchor=Anchor.LEFT).at(x=10, z=18)
        body = plate + ear
        body = body + boss
        body = body - bore
        model = body.mirror([ear, boss, bore], Plane.YZ)
        """
      Then in every program there is 1 solid
      And its volume is 62*46*6 + 2*(8*30*31 + 7*pi*8**2 - 15*pi*4**2) mm3
      Then with thick = 10 mm in every program there is 1 solid
      And its volume is 62*46*6 + 2*(10*30*31 + 7*pi*8**2 - 17*pi*4**2) mm3
      Then with thick = 6 mm in every program there is 1 solid
      And its volume is 62*46*6 + 2*(6*30*31 + 7*pi*8**2 - 13*pi*4**2) mm3

    Scenario Outline: Refuse steps that the solid does not have
      # ---
      # description: >-
      #   Checks a hole that was not added, an empty list and a mirror that is no plane. The message
      #   is about mirror, and not about pattern.
      # ---
      Given the shapes
        """
        plate = Box(60, 40, 10)
        hole = Hole(this.top, d=5, at=(15, 0))
        """
      When I write <text>
      Then it is refused because "<message>"

      Examples:
        | text                                | message                            |
        | plate.mirror(hole, Plane.YZ)        | This is not a step of this solid   |
        | plate.mirror([], Plane.YZ)          | Say what mirror repeats            |
        | (plate + hole).mirror(hole, Axis.X) | mirror needs a plane               |

    @cad
    Scenario: What MitCAD cannot mirror as a step
      # ---
      # description: >-
      #   Checks a post with a hole of its own. MitCAD makes a body of it first, and it cannot mirror
      #   that combine.
      # probes: [PROBE-MIRROR-06]
      # ---
      Given the shapes
        """
        post = (Box(10, 10, 20) - Box(4, 4, 30)).at(x=20, z=15)
        """
      And the model (Box(60, 40, 10) + post).mirror(post, Plane.YZ)
      Then MitCAD refuses because MitCAD cannot repeat the step of

    @cad
    Scenario: The short form for a shape with its own hole
      # ---
      # description: >-
      #   Joins the same post and its image without naming a step. Both programs can do that,
      #   because then they mirror the body.
      # ---
      Given the shapes
        """
        post = (Box(10, 10, 20) - Box(4, 4, 30)).at(x=20, z=15)
        """
      And the model Box(60, 40, 10) + post + post.mirror(Plane.YZ)
      Then every backend measures 1 solid
      And its volume is 24000 + 2*(100 - 16)*20 mm3
