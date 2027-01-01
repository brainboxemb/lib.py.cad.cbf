Feature: Extrude

  @EXTRUDE-01
  Rule: A distance goes to the side that the plane faces, or to the other side

    Scenario: Commands for a plate
      # ---
      # description: >-
      #   Checks how a sketch and its extrude are written for SolidCraft, and that MitCAD needs
      #   the same two steps.
      # ---
      Given the sketch on Plane.XY
        """
        Rectangle(60, 40)
        """
      When I write sketch.extrude(10)
      Then SolidCraft receives
        """
        sketch.create: {plane: {origin: [0, 0, 0], x_dir: [1, 0, 0], y_dir: [0, 1, 0]}}
        sketch.line: {points: [[-30, -20], [30, -20], [30, 20], [-30, 20]], closed: true}
        sketch.finish: {}
        solid.extrude: {distance: 10, profiles: all, operation: new, body_name: Body1, touching: one_body}
        """
      And MitCAD uses sketch, extrude

    @cad
    Scenario Outline: Measure an extrude
      # ---
      # description: >-
      #   Checks the three ways to give a height: up, down, and half to each side.
      # ---
      Given the sketch on Plane.XY
        """
        Rectangle(60, 40)
        """
      And the model sketch.extrude(<how>)
      Then every backend measures 1 solid
      And it lies between <minimum> and <maximum>
      And its volume is 60*40*10 mm3

      Examples:
        | how               | minimum         | maximum      |
        | 10                | [-30, -20, 0]   | [30, 20, 10] |
        | -10               | [-30, -20, -10] | [30, 20, 0]  |
        | 10, centered=True | [-30, -20, -5]  | [30, 20, 5]  |

    @cad
    Scenario: Cut ports into the front of a case
      # ---
      # description: >-
      #   Draws three openings on the front of a case and cuts them 2 mm deep. This is how an
      #   author will often use a sketch on a face.
      # ---
      Given the shapes
        """
        body = Box(95, 66, 24, anchor=Anchor.BOTTOM)
        """
      And the sketch on body.front
        """
        Rectangle(10, 4).at(-31.3, 9.5)
        Rectangle(8, 4).at(-16.5, 9.5)
        Rectangle(8, 4).at(-3, 9.5)
        """
      And the model body - sketch.extrude(-2)
      Then every backend measures 1 solid
      And its volume is 95*66*24 - 2*4*(10 + 8 + 8) mm3

    Scenario Outline: Refuse a height that is not right
      # ---
      # description: >-
      #   Checks that a height of zero is refused, and also a negative distance with centered,
      #   because that has no direction.
      # ---
      Given the sketch on Plane.XY
        """
        Circle(d=8)
        """
      When I write sketch.extrude(<how>)
      Then it is refused because <name> must be greater than 0

      Examples:
        | how                | name     |
        | 0                  | height   |
        | -10, centered=True | distance |

  @EXTRUDE-02
  Rule: An extrude has a bottom on the sketch, a top at the other end, and a side

    @cad
    Scenario Outline: Choose edges of an extrude
      # ---
      # description: >-
      #   Checks that an author can choose the edges of an extrude in the same way as those of a
      #   box.
      # ---
      Given the sketch on Plane.XY
        """
        Rectangle(60, 40)
        """
      And the shapes
        """
        plate = sketch.extrude(10)
        """
      And the model plate.fillet(2, <edges>)
      Then every backend measures 1 solid
      And its volume is 24000 - (4 - pi)*<length> + <corners> mm3

      Examples:
        | edges                                 | length | corners            |
        | Edges.between(plate.side, plate.side) | 40     | 0                  |
        | Edges.around(plate.top)               | 200    | 4*(5/3 - pi/2)*2**3 |

    @cad
    Scenario: Round the wall of a hole that crosses the outline
      # ---
      # description: >-
      #   Cuts a notch in the edge of a plate and rounds all upright edges. The walls of the notch
      #   must count as the side of the extrude too.
      # notes: >-
      #   The notch leaves six corners that point out and two that point in. A round takes
      #   material away at the first, and adds it at the last.
      # ---
      Given the sketch on Plane.XY
        """
        Rectangle(60, 40) - Rectangle(20, 20).at(x=30)
        """
      And the shapes
        """
        plate = sketch.extrude(10)
        """
      And the model plate.fillet(2, Edges.between(plate.side, plate.side))
      Then every backend measures 1 solid
      And its volume is (2400 - 200)*10 - (6 - 2)*(4 - pi)*10 mm3

    @cad
    Scenario Outline: Top is the end that is not on the sketch
      # ---
      # description: >-
      #   Puts a small cylinder on the top and on the bottom of an extrude, up and down. This
      #   shows which end is called top, also when the extrude goes down.
      # ---
      Given the sketch on Plane.XY
        """
        Rectangle(60, 40)
        """
      And the shapes
        """
        plate = sketch.extrude(<height>)
        """
      And the sketch on plate.<face>
        """
        Circle(d=8)
        """
      And the model sketch.extrude(1)
      Then every backend measures 1 solid
      And it lies between <minimum> and <maximum>

      Examples:
        | height | face   | minimum       | maximum     |
        | 10     | top    | [-4, -4, 10]  | [4, 4, 11]  |
        | 10     | bottom | [-4, -4, -1]  | [4, 4, 0]   |
        | -10    | top    | [-4, -4, -11] | [4, 4, -10] |
        | -10    | bottom | [-4, -4, 0]   | [4, 4, 1]   |

  @THROUGH-01
  Rule: From a face it goes into the material, and from a plane to both sides

    Scenario: Commands for a cut through a plate
      # ---
      # description: >-
      #   Checks that the program gets one cut that goes through everything, and no size that CBF
      #   made up.
      # ---
      Given the shapes
        """
        plate = Box(60, 40, 10)
        """
      And the sketch on plate.top
        """
        Rectangle(4, 4)
        """
      When I write plate - sketch.extrude(through_all=True)
      Then SolidCraft receives
        """
        solid.box: {length: 60, width: 40, height: 10, corner: [-30, -20, -5], operation: new, body_name: Body1}
        sketch.create: {plane: {origin: [0, 0, 5], x_dir: [1, 0, 0], y_dir: [0, 1, 0]}}
        sketch.line: {points: [[-2, -2], [2, -2], [2, 2], [-2, 2]], closed: true}
        sketch.finish: {}
        solid.extrude: {through_all: true, through_all2: false, direction: negative, profiles: all, operation: cut, targets: [Body1]}
        """
      And MitCAD uses box, sketch, extrude

    @cad
    Scenario Outline: Measure a cut through everything
      # ---
      # description: >-
      #   Cuts a solid of two plates with a gap between them. What stands on the other side of a face
      #   stays whole, also in a mirror image.
      # ---
      Given the shapes
        """
        plate = Box(60, 40, 10)
        both = plate + Box(60, 40, 10).at(z=20)
        """
      And the sketch on <where>
        """
        Rectangle(4, 4).at(x=10)
        """
      And the model <model>
      Then the total volume in every backend is <plates>*24000 - <cut>*160 mm3

      Examples:
        | where          | model                                                       | plates | cut |
        | plate.top      | plate - sketch.extrude(through_all=True)                    | 1      | 1   |
        | plate.bottom   | plate - sketch.extrude(through_all=True)                    | 1      | 1   |
        | plate.top      | both - sketch.extrude(through_all=True)                     | 2      | 1   |
        | plate.bottom   | both - sketch.extrude(through_all=True)                     | 2      | 2   |
        | Plane.XY       | both - sketch.extrude(through_all=True)                     | 2      | 2   |
        | plate.top      | (both - sketch.extrude(through_all=True)).mirror(Plane.YZ)  | 2      | 1   |
        | plate.top      | (both - sketch.extrude(through_all=True)).mirror(Plane.XY)  | 2      | 1   |
        | plate.top      | both - sketch.extrude(through_all=True).mirror(Plane.YZ)    | 2      | 1   |

    Scenario Outline: Refuse a size next to through_all
      # ---
      # description: >-
      #   Checks that an author gives one of the two, because a size would mean nothing.
      # ---
      Given the sketch on Plane.XY
        """
        Circle(d=8)
        """
      When I write sketch.extrude(<how>)
      Then it is refused because "<reason>"

      Examples:
        | how                              | reason                                |
        |                                  | either a distance or through_all=True |
        | 10, through_all=True             | either a distance or through_all=True |
        | through_all=True, centered=True  | either a distance or through_all=True |

  @THROUGH-02
  Rule: It can be placed, repeated and mirrored, and every copy cuts all pieces

    Scenario: Commands for a pattern of a cut
      # ---
      # description: >-
      #   Checks that the program gets one cut and a pattern of it, so that you can edit the
      #   pattern there.
      # ---
      Given the shapes
        """
        plate = Box(60, 40, 10)
        """
      And the sketch on plate.top
        """
        Rectangle(4, 4)
        """
      When I write plate - sketch.extrude(through_all=True).pattern(Linear(4, x=6, skip=[2]))
      Then SolidCraft receives
        """
        solid.box: {length: 60, width: 40, height: 10, corner: [-30, -20, -5], operation: new, body_name: Body1}
        sketch.create: {plane: {origin: [0, 0, 5], x_dir: [1, 0, 0], y_dir: [0, 1, 0]}}
        sketch.line: {points: [[-2, -2], [2, -2], [2, 2], [-2, 2]], closed: true}
        sketch.finish: {}
        solid.extrude: {through_all: true, through_all2: false, direction: negative, profiles: all, operation: cut, targets: [Body1], name: Opening 1}
        solid.pattern.rectangular: {dir1: [6, 0, 0], count1: 4, spacing1: 6, features: [Opening 1], participants: [Body1], name: Pattern 1, skip: [3]}
        """
      And MitCAD uses box, sketch, extrude, rectangular_pattern

    @cad
    Scenario Outline: Repeat a cut through everything
      # ---
      # description: >-
      #   Checks two cuts that cross and leave four pieces, and a second cut after the plate already
      #   fell apart. The second one must not miss a piece.
      # ---
      Given the shapes
        """
        plate = Box(60, 40, 10)
        """
      And the sketch on plate.top
        """
        Rectangle(4, 70)
        """
      And the shapes
        """
        slit = sketch.extrude(through_all=True)
        """
      And the model <model>
      Then the total volume in every backend is <volume> mm3

      Examples:
        | model                                                   | volume                   |
        | plate - slit.at(x=10, z=5)                              | 56*40*10                 |
        | plate - slit.pattern(Linear(3, x=10))                   | (60 - 12)*40*10          |
        | plate - slit.pattern(Circular(4))                       | (60 - 4)*(40 - 4)*10     |
        | plate - slit.pattern(Linear(3, x=10)) - slit.copy().rotate(z=90) | (60 - 12)*(40 - 4)*10 |
        | plate - slit.pattern(Linear(2, x=5)).pattern(Linear(2, x=12)) | (60 - 16)*40*10    |
        | plate - slit - slit.copy().move(x=20)                   | (60 - 8)*40*10           |
        | plate - slit - slit.copy().rotate(z=90)                 | (60 - 4)*(40 - 4)*10     |
        | plate - slit - Box(70, 4, 20)                           | (60 - 4)*(40 - 4)*10     |
        | plate - Box(70, 4, 20) - slit                           | (60 - 4)*(40 - 4)*10     |
        | (plate - slit) & Box(30, 60, 60)                        | (30 - 4)*40*10           |

    @cad
    Scenario Outline: Measure where the copies of a cut are
      # ---
      # description: >-
      #   Leaves out places, turns the whole solid, lets one copy miss the plate, and turns a copy
      #   off the plane of the sketch, where it goes through 35 mm in place of 10 mm. That copy
      #   shares a cube of 4 mm with the first cut.
      # ---
      Given the shapes
        """
        plate = Box(<size>)
        """
      And the sketch on plate.top
        """
        Rectangle(4, 4).at(x=10)
        """
      And the shapes
        """
        opening = sketch.extrude(through_all=True)
        """
      And the model <model>
      Then every backend measures 1 solid
      And its volume is 24000 - (<cut>) mm3

      Examples:
        | size       | model                                                                       | cut             |
        | 60, 40, 10 | plate - opening.pattern(Rectangular(2, 3, x=8, y=12, centered=True, skip=[(0, 0), (1, 1)])) | 4*160 |
        | 60, 40, 10 | (plate - opening.pattern(Circular(4))).rotate(x=30, z=20).move(y=5)         | 4*160           |
        | 60, 40, 10 | plate - opening.pattern(Linear(3, x=12))                                    | 2*160           |
        | 40, 60, 10 | plate - opening.pattern(Circular(2, angle=90, axis=Axis.X))                 | 160 + 35*16 - 64 |

    @cad
    Scenario Outline: The image of an opening that is not symmetric
      # ---
      # description: >-
      #   Cuts an L and its image through a plate, and fills the image with an L that was drawn
      #   there. The plate has one hole left only when the image is at its right place and the right
      #   way around.
      # ---
      Given the shapes
        """
        plate = Box(80, 60, 10)
        """
      And the sketch left on Plane.XY.offset(-5)
        """
        Outline(-28, -20).right(14).up(5).left(8).up(9).left(6).close()
        """
      And the sketch right on Plane.XY.offset(-5)
        """
        Outline(28, -20).left(14).up(5).right(8).up(9).right(6).close()
        """
      And the shapes
        """
        opening = left.extrude(through_all=True)
        cut = plate - opening - opening.mirror(Plane.YZ)
        """
      And the model <model>
      Then every backend measures 1 solid
      And its volume is <volume> mm3

      Examples:
        | model                        | volume              |
        | cut                          | 48000 - 2*124*10    |
        | cut + right.extrude(10)      | 48000 - 124*10      |

    @cad
    Scenario Outline: The image of a row, and about a plane that is turned
      # ---
      # description: >-
      #   Cuts round openings and their image. The plane at 45 degrees puts the hole at 27.07, -2.93,
      #   which is inside the plate too.
      # ---
      Given the shapes
        """
        plate = Box(80, 60, 10)
        """
      And the sketch on plate.top
        """
        Circle(d=6).at(<x>, -20)
        """
      And the shapes
        """
        opening = sketch.extrude(through_all=True)
        row = opening.pattern(Linear(3, y=15))
        """
      And the model <model>
      Then every backend measures 1 solid
      And its volume is 48000 - <holes>*pi*3**2*10 mm3

      Examples:
        | x   | model                                                              | holes |
        | -30 | plate - row - row.mirror(Plane.YZ)                                 | 6     |
        | -30 | plate - row.mirror(Plane.YZ)                                       | 3     |
        | 10  | plate - opening - opening.mirror(Box(10, 10, 10).rotate(z=45).right) | 2     |
        | 10  | plate - opening.mirror(Box(10, 10, 10).rotate(z=45).right)         | 1     |

    @cad
    Scenario: MitCAD refuses only the image of a text
      # ---
      # description: >-
      #   Checks that the message says what to do. MitCAD has no plane that is an image, and CBF
      #   cannot draw letters the other way around.
      # ---
      Given the shapes
        """
        plate = Box(60, 40, 10)
        """
      And the sketch on plate.top
        """
        Text("F", height=12)
        """
      And the model plate - sketch.extrude(through_all=True).mirror(Plane.YZ)
      Then MitCAD refuses because This program cannot cut only the image of a text through everything

    @cad
    Scenario: Break the edges of the openings
      # ---
      # description: >-
      #   Checks that an author can choose the rims of the openings, as those of any other cut.
      # ---
      Given the shapes
        """
        plate = Box(60, 40, 10)
        """
      And the sketch on plate.top
        """
        Rectangle(4, 4)
        """
      And the shapes
        """
        openings = sketch.extrude(through_all=True).pattern(Linear(3, x=10))
        """
      And the model (plate - openings).chamfer(1, Edges.between(plate.top, openings.side))
      Then every backend measures 1 solid
      And its volume is 24000 - 3*(4*4*9 + (16 + 36 + 24)/3) mm3

  @THROUGH-03
  Rule: It has no size of its own, so an author can only cut with it

    Scenario Outline: Refuse it where a size is needed
      # ---
      # description: >-
      #   Checks that a mistake is refused when the author writes it, or before a CAD program
      #   starts when it is the whole model.
      # ---
      Given the shapes
        """
        plate = Box(60, 40, 10)
        """
      And the sketch on plate.top
        """
        <drawing>
        """
      When I write <model>
      Then it is refused because "<reason>"

      Examples:
        | drawing                       | model                                                 | reason          |
        | Circle(d=8)                   | plate + sketch.extrude(through_all=True)              | no size         |
        | Circle(d=8)                   | plate & sketch.extrude(through_all=True)              | no size         |
        | Circle(d=8)                   | sketch.extrude(through_all=True) - plate              | no size         |
        | Circle(d=8)                   | sketch.extrude(through_all=True).fillet(1, plate.top) | no size         |
        | Circle(d=8) - Circle(d=4)     | plate - sketch.extrude(through_all=True)              | Give a distance |

  @THROUGH-04
  Rule: It must cut something

    @cad
    Scenario: Refuse a drawing beside the solid
      # ---
      # description: >-
      #   Checks that a cut that hits nothing is refused, because that is a mistake in the place.
      # ---
      Given the shapes
        """
        plate = Box(60, 40, 10)
        """
      And the sketch on plate.top
        """
        Circle(d=8).at(x=50)
        """
      And the model plate - sketch.extrude(through_all=True)
      Then every backend refuses because does not cut anything away

    @cad
    Scenario: Refuse a pattern of which no copy hits
      # ---
      # description: >-
      #   Checks that a step that is much too large is refused, although the first cut is right.
      # ---
      Given the shapes
        """
        plate = Box(60, 40, 10)
        """
      And the sketch on plate.top
        """
        Circle(d=8)
        """
      And the model plate - sketch.extrude(through_all=True).pattern(Linear(3, x=100))
      Then every backend refuses because does not cut anything away
