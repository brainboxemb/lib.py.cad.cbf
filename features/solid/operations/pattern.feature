Feature: Pattern
  # ---
  # notes: >-
  #   A chamfer of 1 mm makes a cone of a hole with radius r: pi/3*(r**2 + r*(r + 1) + (r +
  #   1)**2) instead of pi*r**2. For r = 4 that takes away pi*(61/3 - 16) mm3 more.
  # ---

  Background:
    Given the shapes
      """
      plate = Box(100, 60, 10)
      hole = Cylinder(d=8, h=20)
      grid = Rectangular(3, 2, x=30, y=40, centered=True)
      holes = hole.pattern(grid)
      """

  @PATTERN-01
  Rule: pattern gives the solid and its copies as one solid

    Scenario: Commands for a row
      # ---
      # description: >-
      #   Checks that both programs get their own pattern command with all bodies in one join, so
      #   that you can edit the pattern in the program.
      # ---
      Given the model Box(2, 2, 2).pattern(Linear(3, x=20))
      Then SolidCraft receives
        """
        solid.box: {length: 2, width: 2, height: 2, corner: [-1, -1, -1], operation: new, body_name: Body1}
        solid.pattern.rectangular: {dir1: [20, 0, 0], count1: 3, spacing1: 20, bodies: [Body1], body_names: [Body2, Body3]}
        solid.combine: {operation: join, target: Body1, tools: [Body2, Body3], keep_tools: false, touching: one_body}
        """
      And MitCAD receives
        """
        F1: {type: box, corner: [-1, -1], length: 2, width: 2, height: 2, symmetric: false, operation: new_body, participants: [],
             plane: {origin: [0, 0, -1], normal: [0, 0, 1], x_axis: [1, 0, 0]}}
        F2: {type: rectangular_pattern, distance_type: spacing, objects: {type: bodies, bodies: [F1.b0]},
             direction1: {axis: {origin: [0, 0, 0], direction: [20, 0, 0]}, quantity: 3, distance: 20}}
        F3: {type: combine, target: F1.b0, tools: [F2.b0, F2.b1], operation: join, keep_tools: false, new_component: false}
        """

    Scenario: A count of 1 gives only the shape
      # ---
      # description: >-
      #   Checks that a model may calculate a count that turns out to be 1. There is nothing to
      #   repeat then.
      # ---
      Given the model hole.pattern(Linear(1, x=20))
      Then SolidCraft uses solid.cylinder
      And MitCAD uses cylinder

    Scenario: The shape itself stays as it is
      # ---
      # description: Checks that you can use a hole on its own after you made a pattern of it.
      # ---
      When I load a file with
        """
        from cbf import Box, Cylinder, Linear
        hole = Cylinder(d=8, h=20)
        holes = hole.pattern(Linear(3, x=20))
        model = Box(60, 40, 10) - hole
        """
      Then it is the same model as Box(60, 40, 10) - Cylinder(d=8, h=20)

    @cad
    Scenario Outline: Measure copies that touch, or are loose
      # ---
      # description: >-
      #   Checks that the copies are one solid, also when they do not touch, and that you can join
      #   something to them.
      # ---
      Given the model <model>
      Then every backend measures 1 solid
      And its volume is <volume> mm3

      Examples:
        | model                                                       | volume |
        | Box(10, 5, 5).pattern(Linear(3, x=10))                      | 750    |
        | Box(5, 5, 5).pattern(Linear(3, x=10))                       | 375    |
        | Box(5, 5, 5).pattern(Linear(3, x=5)) + Box(5, 5, 5).move(y=5) | 500  |

    @cad
    Scenario Outline: A pattern is placed as one solid
      # ---
      # description: >-
      #   Checks that the copies move and turn along with the shape that they are a part of, and
      #   that the row then goes in the turned direction.
      # ---
      Given the model Box(2, 2, 2).pattern(Linear(3, x=20)).<placement>
      Then every backend measures 1 solid
      And it lies between <minimum> and <maximum>

      Examples:
        | placement      | minimum      | maximum     |
        | move(y=5)      | [-1, 4, -1]  | [41, 6, 1]  |
        | rotate(z=90)   | [-1, -1, -1] | [1, 41, 1]  |

  @PATTERN-02
  Rule: Everything that is cut with a pattern is cut at once

    @cad
    Scenario Outline: Measure a plate that is cut with a pattern
      # ---
      # description: >-
      #   Cuts with a grid, with a pattern of a pattern, with a joined shape, and with a pattern of
      #   which one copy misses the plate.
      # ---
      Given the model plate - <tool>
      Then every backend measures 1 solid
      And its volume is 100*60*10 - <holes>*pi*4**2*10 mm3

      Examples:
        | tool                                                              | holes |
        | holes                                                             | 6     |
        | hole.move(x=12).pattern(Linear(2, x=11)).pattern(Circular(6))     | 12    |
        | (hole + hole.copy().move(x=10)).pattern(Linear(2, y=20))          | 4     |
        | hole.move(x=-40).pattern(Linear(6, x=20))                         | 5     |

    @cad
    Scenario: A pattern that splits a solid
      # ---
      # description: >-
      #   Cuts a bar into four pieces with one pattern. No piece may be missed, although a program
      #   gives every piece another name.
      # ---
      Given the model Box(100, 10, 10) - Box(4, 20, 20).move(x=-20).pattern(Linear(3, x=20))
      Then every backend measures 4 solids
      And the total volume is (100 - 3*4)*10*10 mm3

    @cad
    Scenario: Repeat a solid that fell apart
      # ---
      # description: >-
      #   Repeats a bar that was cut in two. Both pieces must be in every copy.
      # ---
      Given the model (Box(30, 4, 4) - Box(2, 9, 9)).pattern(Linear(3, y=20))
      Then the total volume in every backend is 3*28*4*4 mm3

    @cad
    Scenario: Keep what a pattern shares with a solid
      # ---
      # description: Checks that an intersection keeps the material of every copy.
      # ---
      Given the model plate & Box(5, 5, 99).pattern(Linear(3, y=10))
      Then the total volume in every backend is 3*5*5*10 mm3

  @PATTERN-03
  Rule: A face of a pattern is that face on every copy

    @cad
    Scenario Outline: Cut off the rims of all holes at once
      # ---
      # description: >-
      #   Chooses the rims with one choice, also when the plate was moved and turned afterwards, and
      #   when the holes are a pattern of a pattern.
      # ---
      Given the shapes
        """
        rings = hole.move(x=12).pattern(Linear(2, x=11)).pattern(Circular(6))
        """
      And the model <model>
      Then every backend measures 1 solid
      And its volume is 60000 - <holes>*(pi*4**2*10 + pi*(61/3 - 16)) mm3

      Examples:
        | model                                                                                           | holes |
        | (plate - holes).chamfer(1, Edges.between(plate.top, holes.side))                                | 6     |
        | (plate - holes).rotate(x=30, z=20).move(y=5).chamfer(1, Edges.between(plate.top, holes.side))    | 6     |
        | (plate - rings).chamfer(1, Edges.between(plate.top, rings.side))                                | 12    |

    @cad
    Scenario: Finish a shape before you repeat it, or after
      # ---
      # description: >-
      #   Repeats a post with round corners, and cuts off its whole upper rim after that. The round
      #   corners of every copy count as its side. Doing the rim first gives the same volume.
      # notes: >-
      #   The rim is 4 lines of 2 mm and 4 arcs. A chamfer of 0.5 mm takes away 0.125 mm2 along the
      #   lines. At the corners a cylinder of radius 1 loses pi*(1/2 - 7/24) in total.
      # ---
      Given the shapes
        """
        post = Box(4, 4, 10).fillet(1, Edges.along(Axis.Z))
        posts = post.pattern(Linear(3, x=20))
        """
      And the model posts.chamfer(0.5, Edges.between(posts.side, posts.top))
      Then every backend measures 1 solid
      And its volume is 3*((16 - (4 - pi))*10 - 4*2*0.125 - pi*(1/2 - 7/24)) mm3

    @cad
    Scenario: Choose a face of a part that was joined first
      # ---
      # description: >-
      #   Repeats a hole and its wide upper part as one shape. Giving that part the same layout
      #   tells which rims are meant.
      # ---
      Given the shapes
        """
        wide = Cylinder(d=12, h=4).move(z=5)
        """
      And the model (plate - (hole + wide).pattern(grid)).chamfer(1, Edges.between(plate.top, wide.pattern(grid).side))
      Then every backend measures 1 solid
      And its volume is 60000 - 6*pi*(4**2*8 + 6**2*1 + (36 + 42 + 49)/3) mm3

    @cad
    Scenario: Some copies do not have the edge
      # ---
      # description: >-
      #   Cuts off the rims when one of the holes misses the plate. The others are still cut off.
      # ---
      Given the shapes
        """
        row = hole.move(x=-40).pattern(Linear(6, x=20))
        """
      And the model (plate - row).chamfer(1, Edges.between(plate.top, row.side))
      Then every backend measures 1 solid
      And its volume is 60000 - 5*(pi*4**2*10 + pi*(61/3 - 16)) mm3

    @cad
    Scenario: More holes than a program takes in one question
      # ---
      # description: >-
      #   Cuts off 169 rims at once. SolidCraft answers about at most 256 points in one question, and
      #   every hole has three faces.
      # ---
      Given the shapes
        """
        sheet = Box(280, 280, 10)
        many = hole.pattern(Rectangular(13, 13, x=20, y=20, centered=True))
        """
      And the model (sheet - many).chamfer(1, Edges.between(sheet.top, many.side))
      Then every backend measures 1 solid
      And its volume is 280*280*10 - 169*(pi*4**2*10 + pi*(61/3 - 16)) mm3

  @PATTERN-04
  Rule: A pattern does not guess which copy is meant

    @cad
    Scenario Outline: Refuse a face that is not on the solid
      # ---
      # description: >-
      #   Checks a hole without its pattern, which could be any of the holes, and an edge that none of
      #   the copies has.
      # ---
      Given the model (plate - holes).chamfer(1, Edges.between(plate.<face>, <hole>.side))
      Then every backend refuses because <reason>

      Examples:
        | face | hole  | reason                    |
        | top  | hole  | that is not in this solid |
        | left | holes | No edge found             |

    Scenario Outline: Refuse what one place is needed for
      # ---
      # description: >-
      #   Checks that you cannot draw on a face that is at many places, and that pattern needs a
      #   layout and not a number.
      # ---
      When I write <text>
      Then it is refused because "<message>"

      Examples:
        | text              | message                 |
        | holes.top.plane   | You cannot draw on the top |
        | hole.pattern(6)   | pattern needs a layout  |

  @PATTERN-05
  Rule: skip leaves out places, and the others stay where they are

    Scenario: Commands for a grid with places left out
      # ---
      # description: >-
      #   Leaves out the last of the three columns in the first row, and the middle one in the
      #   second row. The programs count the places in another order, and SolidCraft begins at 1.
      #   Both keep the names of the bodies that are not there.
      # ---
      Given the model Box(2, 2, 2).pattern(Rectangular(3, 2, x=30, y=40, skip=[(2, 0), (1, 1)]))
      Then SolidCraft receives
        """
        solid.box: {length: 2, width: 2, height: 2, corner: [-1, -1, -1], operation: new, body_name: Body1}
        solid.pattern.rectangular: {dir1: [30, 0, 0], count1: 3, spacing1: 30, dir2: [0, 40, 0], count2: 2, spacing2: 40, bodies: [Body1], body_names: [Body2, Body3, Body4, Body5, Body6], skip: [4, 5]}
        solid.combine: {operation: join, target: Body1, tools: [Body2, Body3, Body6], keep_tools: false, touching: one_body}
        """
      And MitCAD receives
        """
        F1: {type: box, corner: [-1, -1], length: 2, width: 2, height: 2, symmetric: false, operation: new_body, participants: [],
             plane: {origin: [0, 0, -1], normal: [0, 0, 1], x_axis: [1, 0, 0]}}
        F2: {type: rectangular_pattern, distance_type: spacing, objects: {type: bodies, bodies: [F1.b0]}, suppressed_elements: [2, 4],
             direction1: {axis: {origin: [0, 0, 0], direction: [30, 0, 0]}, quantity: 3, distance: 30},
             direction2: {axis: {origin: [0, 0, 0], direction: [0, 40, 0]}, quantity: 2, distance: 40}}
        F3: {type: combine, target: F1.b0, tools: [F2.b0, F2.b2, F2.b4], operation: join, keep_tools: false, new_component: false}
        """

    @cad
    Scenario Outline: Leave out places, also the first one
      # ---
      # description: >-
      #   Cuts holes in a plate with every layout. Afterwards it fills the places where a hole must
      #   be with pins that fit exactly, so the full plate only comes back when every hole is at
      #   the right place. The programs cannot leave out the first place themselves.
      # ---
      Given the shapes
        """
        pin = Cylinder(d=8, h=10)
        """
      And the model plate - hole.pattern(<layout>) + (<pins>)
      Then every backend measures 1 solid
      And its volume is 60000 mm3

      Examples: In a row
        | layout                                   | pins                                                |
        | Linear(4, x=10, skip=[1])                | pin + pin.copy().move(x=20) + pin.copy().move(x=30) |
        | Linear(4, x=10, skip=[0, 2])             | pin.copy().move(x=10) + pin.copy().move(x=30)       |
        | Linear(4, x=10, skip=[0, 1, 3])          | pin.copy().move(x=20)                               |
        | Linear(3, x=20, centered=True, skip=[0]) | pin + pin.copy().move(x=20)                         |

      Examples: In a grid
        | layout                                                                                      | pins                                                                                                  |
        | Rectangular(2, 2, x=20, y=15, skip=[(0, 0)])                                                | pin.copy().move(x=20) + pin.copy().move(y=15) + pin.copy().move(x=20, y=15)                           |
        | Rectangular(2, 2, x=20, y=15, skip=[(0, 0), (1, 0)])                                        | pin.copy().move(y=15) + pin.copy().move(x=20, y=15)                                                   |
        | Rectangular(3, 3, x=20, y=20, centered=True, skip=[(0, 0), (0, 2), (2, 0), (2, 2)])         | pin + pin.copy().move(x=20) + pin.copy().move(x=-20) + pin.copy().move(y=20) + pin.copy().move(y=-20) |
        | Rectangular(3, 3, x=20, y=20, centered=True, skip=[(0, 0), (0, 1), (0, 2), (1, 1), (2, 0)]) | pin.copy().move(y=20) + pin.copy().move(y=-20) + pin.copy().move(x=20) + pin.copy().move(x=20, y=20)  |

    @cad
    Scenario Outline: Leave out places around an axis
      # ---
      # description: >-
      #   Checks the same for a full turn and for a part of one, with bars that point outwards.
      # ---
      Given the shapes
        """
        bar = Box(6, 2, 4).move(x=20)
        """
      And the model bar.pattern(<layout>)
      Then every backend measures 1 solid
      And it lies between <minimum> and <maximum>
      And its volume is <count>*48 mm3

      Examples:
        | layout                                | minimum        | maximum     | count |
        | Circular(4, skip=[2])                 | [-1, -23, -2]  | [23, 23, 2] | 3     |
        | Circular(4, skip=[0])                 | [-23, -23, -2] | [1, 23, 2]  | 3     |
        | Circular(4, skip=[0, 1])              | [-23, -23, -2] | [1, 1, 2]   | 2     |
        | Circular(3, angle=180, skip=[0])      | [-23, -1, -2]  | [1, 23, 2]  | 2     |
        | Circular(3, angle=180, skip=[1])      | [-23, -1, -2]  | [23, 1, 2]  | 2     |
        | Circular(3, angle=-180, skip=[0, 2])  | [-1, -23, -2]  | [1, -17, 2] | 1     |

    @cad
    Scenario Outline: Choose the rims of the holes that are left
      # ---
      # description: >-
      #   Cuts off the rims of a grid with one choice, when the first hole is left out, and when all
      #   corners are. For the last one the programs get a pattern for every row.
      # ---
      Given the shapes
        """
        some = hole.pattern(Rectangular(3, 3, x=20, y=20, centered=True, skip=<skip>))
        """
      And the model (plate - some).chamfer(1, Edges.between(plate.top, some.side))
      Then every backend measures 1 solid
      And its volume is 60000 - <holes>*(pi*4**2*10 + pi*(61/3 - 16)) mm3

      Examples:
        | skip                               | holes |
        | [(0, 0), (1, 1)]                   | 7     |
        | [(0, 0), (0, 2), (2, 0), (2, 2)]   | 5     |

    @cad
    Scenario: Repeat a pattern with places left out
      # ---
      # description: >-
      #   Repeats a row without its middle, so that a program has to copy several bodies and leave
      #   out a place again.
      # ---
      Given the shapes
        """
        row = hole.move(y=12).pattern(Linear(3, x=10, skip=[1]))
        rows = row.pattern(Linear(4, y=-9, skip=[2]))
        """
      And the model (plate - rows).chamfer(0.2, Edges.between(plate.top, rows.side))
      Then every backend measures 1 solid
      And its volume is 60000 - 6*pi*(4**2*9.8 + (16 + 16.8 + 17.64)/3*0.2) mm3

  @PATTERN-06
  Rule: A place that cannot be left out is refused

    Scenario Outline: Refuse a wrong place
      # ---
      # description: >-
      #   Checks that a place that does not exist, is not a place, or is there twice gives a message
      #   when the author writes it, and so does a pattern of which nothing is left.
      # ---
      When I write hole.pattern(<layout>)
      Then it is refused because "<message>"

      Examples:
        | layout                                       | message                                       |
        | Linear(4, x=9, skip=[4])                     | has the place 4, but the last one is 3        |
        | Linear(4, x=9, skip=[-1])                    | has the place -1, but the last one is 3       |
        | Linear(4, x=9, skip=[1, 1])                  | has the place 1 more than once                |
        | Linear(2, x=9, skip=[0, 1])                  | leaves nothing                                |
        | Linear(4, x=9, skip=2)                       | must be a list of places                      |
        | Circular(4, skip=[1.5])                      | A place in skip is like 2                     |
        | Rectangular(3, 2, x=9, y=9, skip=[2])        | A place in skip is like (4, 3)                |
        | Rectangular(3, 2, x=9, y=9, skip=[(2, 2)])   | the place (2, 2), but the last one is (2, 1)  |
