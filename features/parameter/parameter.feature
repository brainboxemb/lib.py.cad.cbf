Feature: Parameters in the CAD program

  @PARAMETER-01
  Rule: A parameter that a size follows is in the design, with its formula

    Scenario: Give the program the parameters and not only the numbers
      # ---
      # description: >-
      #   Checks what a program gets. inner is a calculation, so it follows size and wall. unused
      #   would do nothing in the design, so it is not there.
      # ---
      When I load a file with
        """
        from cbf import Box, Parameter
        size = Parameter(80)
        wall = Parameter(4)
        unused = Parameter(5)
        inner = Parameter(size - 2 * wall)
        model = Box(size, inner, 10)
        """
      Then every design gets the parameters
        """
        size: 80 mm
        wall: 4 mm
        inner: size - 2 * wall
        """

    @cad
    Scenario: Change a size in the program
      # ---
      # description: >-
      #   Builds a plate and then changes size in the CAD program itself. The width is a
      #   calculation, so it follows as well.
      # ---
      When I load a file with
        """
        from cbf import Box, Parameter
        size = Parameter(80)
        model = Box(size, size / 2, 10)
        """
      Then in every program there is 1 solid
      And its volume is 80*40*10 mm3
      Then with size = 100 mm in every program there is 1 solid
      And its volume is 100*50*10 mm3

    @cad
    Scenario Outline: A round corner keeps its place
      # ---
      # description: >-
      #   Changes a radius or the side beside a round corner, and changes it back again. The outside
      #   must stay where it is. The slanted side makes a corner of 45 degrees.
      # notes: >-
      #   A round corner of 90 degrees takes away (1 - pi/4)*r**2 mm2. One of 45 degrees takes away
      #   (tan(67.5) - 3*pi/8)*r**2 mm2, with tan(67.5) = 1 + sqrt(2).
      # probes: [PROBE-SKETCH-05]
      # ---
      When I load a file with
        """
        from cbf import Outline, Parameter, Plane, Rectangle, Sketch
        size = Parameter(80)
        r = Parameter(10)
        with Sketch(Plane.XY) as drawing:
            <drawing>
        model = drawing.extrude(10)
        """
      Then in every program there is 1 solid
      And its volume is (<area> - (<corners>)*10**2)*10 mm3
      Then with r = 5 mm in every program there is 1 solid
      And its volume is (<area> - (<corners>)*5**2)*10 mm3
      Then with r = 15 mm in every program there is 1 solid
      And its volume is (<area> - (<corners>)*15**2)*10 mm3
      Then with r = 10 mm in every program there is 1 solid
      And its volume is (<area> - (<corners>)*10**2)*10 mm3

      Examples:
        | drawing                                                                                                                 | area  | corners                      |
        | Rectangle(80, 40, radius=r)                                                                                             | 3200  | 4 - pi                       |
        | Rectangle(size, 40, radius=r).at(size / 2, 5)                                                                           | 3200  | 4 - pi                       |
        | Rectangle(80, 40, radius=r).rotate(30)                                                                                  | 3200  | 4 - pi                       |
        | Outline(0, 0).line_to(80, 0, radius=r).line_to(80, 40).line_to(40, 40).line_to(40, 20, radius=r).line_to(0, 20).close() | 2400  | 0                            |
        | Outline(0, 0).line_to(80, 0, radius=r).line_to(40, 40).line_to(0, 40).close()                                           | 2400  | 1 + 2**0.5 - 3*pi/8          |

    @cad
    Scenario: A rectangle with round corners grows to one side
      # ---
      # description: >-
      #   Only one end of the rectangle follows the size. The other end must stay where
      #   it is, also after the size went back.
      # probes: [PROBE-SKETCH-05]
      # ---
      When I load a file with
        """
        from cbf import Parameter, Plane, Rectangle, Sketch
        size = Parameter(80)
        with Sketch(Plane.XY) as drawing:
            Rectangle(size, 40, radius=size / 8).at(size / 2, 5)
        model = drawing.extrude(10)
        """
      Then with size = 120 mm in every program there is 1 solid
      And it lies between [0, -15, 0] and [120, 25, 10]
      And its volume is (4800 - (4 - pi)*15**2)*10 mm3
      Then with size = 80 mm in every program there is 1 solid
      And it lies between [0, -15, 0] and [80, 25, 10]
      And its volume is (3200 - (4 - pi)*10**2)*10 mm3

    @cad
    Scenario: What stands at a parameter moves along
      # ---
      # description: >-
      #   Checks a place, and not only a size, for a box that is also turned by a quarter.
      # ---
      When I load a file with
        """
        from cbf import Anchor, Box, Parameter
        size = Parameter(80)
        model = Box(20, 10, 10, anchor=Anchor.BOTTOM).rotate(z=90).at(x=size, z=size / 4)
        """
      Then with size = 100 mm in every program there is 1 solid
      And it lies between [95, -10, 25] and [105, 10, 35]

    @cad
    Scenario: An arc on a sketch follows
      # ---
      # description: >-
      #   Draws half a disc with an arc through a point. Both programs take only numbers for that
      #   point, so CBF ties the arc to a point that does follow.
      # ---
      When I load a file with
        """
        from cbf import Outline, Parameter, Plane, Sketch
        size = Parameter(40)
        with Sketch(Plane.XY) as half:
            Outline(-size / 2, 0).line_to(size / 2, 0).arc_to(-size / 2, 0, through=(0, size / 2)).close()
        model = half.extrude(5)
        """
      Then in every program there is 1 solid
      And its volume is pi*20**2/2*5 mm3
      Then with size = 60 mm in every program there is 1 solid
      And its volume is pi*30**2/2*5 mm3

    @cad
    Scenario: A slot keeps its length when only its width follows
      # ---
      # description: >-
      #   Checks a size that must stay the same. Without a hold on its points, SolidCraft makes
      #   the slot longer when it gets wider.
      # probes: [PROBE-PARAMETER-01]
      # ---
      When I load a file with
        """
        from cbf import Parameter, Plane, Sketch, Slot
        wide = Parameter(12)
        with Sketch(Plane.XY) as drawing:
            Slot(40, wide)
        model = drawing.extrude(1)
        """
      Then with wide = 16 mm in every program there is 1 solid
      And it lies between [-20, -8, 0] and [20, 8, 1]
      And its volume is 24*16 + pi*8**2 mm3

    @cad
    Scenario: Scale and split follow
      # ---
      # description: >-
      #   Scales a box that stands at a parameter, and keeps the last part of it. The programs
      #   take no formula for the point that stays when they scale, so CBF moves the box after it.
      # ---
      When I load a file with
        """
        from cbf import Box, Parameter, Plane, Type
        size = Parameter(40)
        times = Parameter(2, Type.RATIO)
        box = Box(size, 20, 10).at(x=size).scale(times)
        model = box.split(Plane.YZ.offset(size)).positive
        """
      Then in every program there is 1 solid
      And it lies between [40, -20, -10] and [80, 20, 10]
      Then with size = 60 mm, times = 1.5 in every program there is 1 solid
      And it lies between [60, -15, -7.5] and [105, 15, 7.5]

    @cad
    Scenario: A hollow box with a hole follows
      # ---
      # description: >-
      #   Checks a wall, and a hole in a side that itself moves. The hole goes through both walls.
      # ---
      When I load a file with
        """
        from cbf import Box, Parameter, this
        size = Parameter(80)
        wall = Parameter(4)
        box = Box(size, 40, 20).shell(wall, open=this.top)
        model = box.hole(this.right, d=5, at=[(0, 0)])
        """
      Then with size = 100 mm, wall = 5 mm in every program there is 1 solid
      And its volume is 100*40*20 - 90*30*15 - 2*pi*2.5**2*5 mm3

    @cad
    Scenario: The places of a component follow
      # ---
      # description: >-
      #   Checks that both places of one part move apart. MitCAD takes only numbers for a place, so
      #   there CBF moves the part once more.
      # probes: [PROBE-PARAMETER-02]
      # ---
      When I load a file with
        """
        from cbf import Box, Component, Parameter
        size = Parameter(80)
        with Component("Frame") as model:
            with Component("Foot") as foot:
                Box(10, 10, 10)
            foot.at(x=-size / 2)
            foot.copy().at(x=size / 2)
        """
      Then with size = 100 mm in every program there are 2 solids
      And together they lie between [-55, -5, -5] and [55, 5, 5]

  @PARAMETER-02
  Rule: A parameter has the name of its variable

    Scenario Outline: Refuse a parameter without a name that a program can use
      # ---
      # description: >-
      #   Checks a parameter that is only used at once, and a name that is a unit in a CAD program.
      # ---
      When I load a file with
        """
        from cbf import Box, Parameter
        <line>
        """
      Then the file cannot be translated because "<message>"

      Examples:
        | line                                      | message |
        | model = Box(Parameter(80), 10, 10)        | model.py:2: This Parameter has no name. Give it one at the top of the file or of a class, as in size = Parameter(80). |
        | mm = Parameter(80); model = Box(mm, 1, 1) | model.py:2: A parameter cannot have the name 'mm', because it means something else in a CAD program. |

  @PARAMETER-03
  Rule: A parameter has a type, and without one it is a length

    Scenario: The type decides the unit in the program
      # ---
      # description: >-
      #   Checks the unit of every type. A count and a ratio have none, because three holes are not
      #   three millimeters.
      # ---
      When I load a file with
        """
        from cbf import Box, Circle, Linear, Parameter, Sketch, Type, this
        size = Parameter(80)
        tilt = Parameter(5, Type.ANGLE)
        holes = Parameter(3, Type.COUNT)
        part = Parameter(0.5, Type.RATIO)
        plate = Box(size, size * part, 10)
        with Sketch(plate.top) as drill:
            Circle(d=5).pattern(Linear(holes, x=20))
        model = plate.draft(tilt, this.right, fixed=this.bottom) - drill.extrude(-10)
        """
      Then every design gets the parameters
        """
        size: 80 mm
        tilt: 5 deg
        holes: "3"
        part: "0.5"
        """

    Scenario: A calculation gets its type from what comes out of it
      # ---
      # description: >-
      #   Checks that an author gives the type only once. A length divided by a length is a ratio,
      #   and cadmath.floor makes a count of it.
      # ---
      When I load a file with
        """
        from cbf import Box, Circle, Linear, Parameter, Sketch, cadmath
        size = Parameter(80)
        step = Parameter(20)
        holes = Parameter(cadmath.floor(size / step))
        plate = Box(size, 20, 5)
        with Sketch(plate.top) as drill:
            Circle(d=5).pattern(Linear(holes, x=step))
        model = plate - drill.extrude(-5)
        """
      Then every design gets the parameters
        """
        size: 80 mm
        step: 20 mm
        holes: floor(size / step)
        """

    Scenario Outline: Refuse a parameter with another type
      # ---
      # description: >-
      #   Checks the mistake that is easy to make: a number of holes without Type.COUNT is a
      #   length. The message says what to write.
      # ---
      When I load a file with
        """
        from cbf import *
        size = Parameter(80)
        tilt = Parameter(5, Type.ANGLE)
        model = <model>
        """
      Then the file is refused with "<message>"

      Examples:
        | model                                      | message |
        | Box(1, 1, 1).pattern(Linear(size, x=2))    | count is a whole number, and size is a length. Give it that type, as in size = Parameter(80, Type.COUNT). |
        | Box(1, 1, 1).pattern(Linear(size / 2, x=2)) | count is a whole number, and size / 2 is a length. Check the types of the parameters in it. |
        | Box(tilt, 1, 1)                            | length is a length, and tilt is an angle. Give it that type, as in tilt = Parameter(5, Type.LENGTH). |
        | Box(1, 1, 1).scale(size)                   | factor is a ratio, and size is a length. Give it that type, as in size = Parameter(80, Type.RATIO). |
        | Box(size + tilt, 1, 1)                     | This mixes an angle with a length. Check the Type of the parameters. |
        | Box(Parameter(2.5, Type.COUNT), 1, 1)      | A count must be a whole number, got 2.5. |

    Scenario: A length is in the unit of the model
      # ---
      # description: >-
      #   Checks a model in inches. The parameter is in inches as well, and so is a plain number that
      #   the author adds to it.
      # ---
      When I load a file with
        """
        from cbf import Box, Parameter
        size = Parameter(3)
        inner = Parameter(size - 0.5)
        model = Box(size, inner, 1)
        """
      Then in inches every design gets the parameters
        """
        size: 3 in
        inner: size - 0.5 in
        """

  @PARAMETER-04
  Rule: A calculation with parameters stays a calculation in the CAD program

    @cad
    Scenario Outline: The program calculates the same as Python
      # ---
      # description: >-
      #   Builds a box with a calculated height at size 80, and then changes size in the program.
      #   The heights are calculated by hand.
      # ---
      When I load a file with
        """
        from cbf import Box, Parameter, cadmath, helpers
        size = Parameter(80)
        model = Box(10, 10, <height>)
        """
      Then in every program there is 1 solid
      And its volume is 100*<before> mm3
      Then with size = <changed> mm in every program there is 1 solid
      And its volume is 100*<after> mm3

      Examples:
        | height                                    | before | changed | after |
        | cadmath.min(6, size / 8)                  | 6      | 40      | 5     |
        | cadmath.max(6, size / 8)                  | 10     | 40      | 6     |
        | cadmath.abs(size - 100)                   | 20     | 130     | 30    |
        | helpers.half(size)                        | 40     | 50      | 25    |
        | helpers.midpoint(20, size)                | 50     | 40      | 30    |
        | cadmath.sqrt(size * 20)                   | 40     | 45      | 30    |
        | 10 * cadmath.floor(size / 25)             | 30     | 130     | 50    |
        | 10 * cadmath.ceil(size / 25)              | 40     | 130     | 60    |
        | 10 * cadmath.round(size / 32)             | 30     | 48      | 20    |
        | 20 * cadmath.tan(cadmath.atan(size / 80)) | 20     | 160     | 40    |
        | 40 * cadmath.sin(cadmath.atan(size / 80)) * cadmath.sin(cadmath.atan(size / 80)) | 20 | 160 | 32 |
        | 40 * cadmath.cos(cadmath.atan(size / 80)) * cadmath.cos(cadmath.atan(size / 80)) | 20 | 160 | 8  |
        | (size - 20) / 3 * 2 + 5                   | 45     | 50      | 25    |

  @PARAMETER-05
  Rule: The number of copies can follow a parameter

    @cad
    Scenario: A longer plate gets more holes
      # ---
      # description: >-
      #   Changes only the length in the program. The plate goes from four holes to seven.
      # ---
      When I load a file with
        """
        from cbf import Box, Circle, Linear, Parameter, Sketch, cadmath
        size = Parameter(80)
        holes = Parameter(cadmath.floor((size - 20) / 20) + 1)
        plate = Box(size, 20, 5)
        with Sketch(plate.top) as drill:
            Circle(d=8).pattern(Linear(holes, x=20, centered=True))
        model = plate - drill.extrude(-5)
        """
      Then in every program there is 1 solid
      And its volume is 80*20*5 - 4*pi*4**2*5 mm3
      Then with size = 140 mm in every program there is 1 solid
      And its volume is 140*20*5 - 7*pi*4**2*5 mm3

    @cad
    Scenario: More holes in a circle
      # ---
      # description: Checks a count that is a parameter itself, for copies around a center.
      # ---
      When I load a file with
        """
        from cbf import Circle, Circular, Cylinder, Parameter, Sketch, Type
        holes = Parameter(4, Type.COUNT)
        disc = Cylinder(d=60, h=5)
        with Sketch(disc.top) as drill:
            Circle(d=6).at(x=20).pattern(Circular(holes))
        model = disc - drill.extrude(-5)
        """
      Then with holes = 7 in every program there is 1 solid
      And its volume is pi*30**2*5 - 7*pi*3**2*5 mm3

    @cad
    Scenario Outline: More cuts through everything
      # ---
      # description: >-
      #   Checks a count that follows, for a cut without a depth. The pattern can be on the sketch or
      #   repeat the cut itself.
      # probes: [PROBE-PATTERN-05, PROBE-PATTERN-06]
      # ---
      When I load a file with
        """
        from cbf import Box, Circle, Linear, Parameter, Rectangle, Sketch, Type
        holes = Parameter(2, Type.COUNT)
        plate = Box(100, 40, 5)
        with Sketch(plate.top) as drill:
            <drawing>
        model = plate - drill.extrude(through_all=True)<repeated>
        """
      Then in every program there is 1 solid
      And its volume is 100*40*5 - (<before>)*5 mm3
      Then with holes = 5 in every program there is 1 solid
      And its volume is 100*40*5 - (<after>)*5 mm3

      Examples:
        | drawing                                                 | repeated                    | before      | after       |
        | Circle(d=6).at(x=-40).pattern(Linear(holes, x=20))      |                             | 2*pi*9      | 5*pi*9      |
        | Circle(d=6).at(x=-40)                                   | .pattern(Linear(holes, x=20)) | 2*pi*9    | 5*pi*9      |
        | Circle(d=6).at(x=-40).pattern(Linear(holes, x=20)); Rectangle(4, 4).at(y=12) |        | 2*pi*9 + 16 | 5*pi*9 + 16 |

    @cad
    Scenario: A row of one hole grows in the right direction
      # ---
      # description: >-
      #   Begins with one hole, so nothing in the model file shows where the next one is but the step.
      # ---
      When I load a file with
        """
        from cbf import Box, Circle, Linear, Parameter, Sketch, Type
        holes = Parameter(1, Type.COUNT)
        plate = Box(100, 40, 5)
        with Sketch(plate.top) as drill:
            Circle(d=6).at(x=-40).pattern(Linear(holes, x=20))
        model = plate - drill.extrude(-5)
        """
      Then with holes = 5 in every program there is 1 solid
      And its volume is 100*40*5 - 5*pi*9*5 mm3

    @cad
    Scenario Outline: More copies of a solid that is cut away or joined
      # ---
      # description: >-
      #   Changes the count to more, to fewer and back again. The program repeats the step, so there is
      #   no list of copies that stays behind.
      # notes: >-
      #   The hole with a point is a revolve of pi*3**2*(4 + 3/3) mm3 in the plate.
      # ---
      When I load a file with
        """
        from cbf import *
        holes = Parameter(3, Type.COUNT)
        plate = Box(100, 20, 10)
        with Sketch(Plane.XZ) as half:
            Outline(0, 7).line_to(3, 7).line_to(3, 1).line_to(0, -2).close()
        tool = <tool>.at(x=-40)
        model = <model>
        """
      Then in every program there is 1 solid
      And its volume is 20000 + 3*(<one>) mm3
      Then with holes = 6 in every program there is 1 solid
      And its volume is 20000 + 6*(<one>) mm3
      Then with holes = 2 in every program there is 1 solid
      And its volume is 20000 + 2*(<one>) mm3
      Then with holes = 3 in every program there is 1 solid
      And its volume is 20000 + 3*(<one>) mm3

      Examples:
        | tool                                     | model                                             | one                        |
        | Cylinder(d=6, h=20)                      | plate - tool.pattern(Linear(holes, x=15))         | -pi*3**2*10                |
        | half.revolve(Axis.Y)                     | plate - tool.pattern(Linear(holes, x=15))         | -pi*3**2*(4 + 3/3)         |
        | Cylinder(d=6, h=20)                      | plate + tool.pattern(Linear(holes, x=15))         | pi*3**2*10                 |
        | Cylinder(d=6, h=20)                      | (plate - tool).pattern(tool, Linear(holes, x=15)) | -pi*3**2*10                |

    @cad
    Scenario: More holes, each with its chamfer
      # ---
      # description: >-
      #   Repeats a hole and its chamfer together, so every new hole gets one too.
      # ---
      When I load a file with
        """
        from cbf import Box, Cylinder, Edges, Linear, Parameter, Type
        holes = Parameter(3, Type.COUNT)
        plate = Box(100, 20, 10)
        hole = Cylinder(d=8, h=20).at(x=-40)
        drilled = plate - hole
        beveled = drilled.chamfer(1, Edges.between(plate.top, hole.side))
        model = beveled.pattern([hole, beveled], Linear(holes, x=15))
        """
      Then with holes = 6 in every program there is 1 solid
      And its volume is 20000 - 6*(pi*4**2*10 + pi*(61/3 - 16)) mm3
      Then with holes = 2 in every program there is 1 solid
      And its volume is 20000 - 2*(pi*4**2*10 + pi*(61/3 - 16)) mm3
      Then with holes = 3 in every program there is 1 solid
      And its volume is 20000 - 3*(pi*4**2*10 + pi*(61/3 - 16)) mm3

    @cad
    Scenario: Refuse a chamfer after a pattern whose count follows
      # ---
      # description: >-
      #   Checks that a chamfer does not silently leave out the holes that come later.
      # ---
      When I load a file with
        """
        from cbf import Box, Cylinder, Edges, Linear, Parameter, Type
        count = Parameter(3, Type.COUNT)
        plate = Box(100, 20, 10)
        holes = Cylinder(d=8, h=20).at(x=-40).pattern(Linear(count, x=15))
        model = (plate - holes).chamfer(1, Edges.between(plate.top, holes.side))
        """
      Then every backend refuses because The number of edges of

    Scenario Outline: Refuse copies that cannot follow
      # ---
      # description: >-
      #   Checks two things that a program cannot change afterwards: how many loose copies of a solid
      #   there are, because every copy gets a name, and the direction of a row.
      # ---
      When I load a file with
        """
        from cbf import *
        size = Parameter(80)
        holes = Parameter(3, Type.COUNT)
        model = Box(1, 1, 1).pattern(<layout>)
        """
      Then the file cannot be translated because "<message>"

      Examples:
        | layout                 | message |
        | Linear(holes, x=2)     | model.py:4: The number of copies of a solid that |
        | Linear(3, x=20, y=size) | model.py:4: The direction of these copies would change with a parameter. |

  @PARAMETER-06
  Rule: A size never stops following a parameter without a message

    Scenario Outline: Refuse what would lose the link
      # ---
      # description: >-
      #   Checks a comparison, a function of Python itself and an angle that no program lets
      #   follow. Every one of them would give a size that stays the same in the CAD program.
      # ---
      When I load a file with
        """
        from cbf import *
        from math import sqrt
        size = Parameter(80)
        model = <model>
        """
      Then the file is refused with "<message>"

      Examples:
        | model                             | message |
        | Box(9 if size > 50 else 5, 1, 1)  | size follows a parameter, so its value can change in the CAD program. Use cadmath.value(...) |
        | Box(sqrt(size), 1, 1)             | size follows a parameter, so its value can change in the CAD program. Use cadmath.value(...) |
        | Box(1, 1, 1).rotate(z=size)       | angle z cannot follow a parameter. Use cadmath.value(...) |
        | Box(9, 1, 1).scale(x=size)        | x cannot follow a parameter. Use cadmath.value(...) |

    Scenario: Take only the number
      # ---
      # description: Checks that cadmath.value gives an ordinary number, which does not follow.
      # ---
      When I load a file with
        """
        from cbf import Box, Parameter, cadmath
        size = Parameter(80)
        model = Box(cadmath.value(size), 10, 5 if cadmath.value(size) > 50 else 3)
        """
      Then it is the same model as Box(80, 10, 5)
      And every design gets the parameters
        """
        {}
        """

  @PARAMETER-07
  Rule: Only the file that is built gives parameters

    Scenario: A parameter of an imported file is a number
      # ---
      # description: >-
      #   Checks that a knob from another file does not fill the design with its own parameters.
      #   Only the size that this file links is one.
      # ---
      Given a model file knob.py with
        """
        from cbf import Cylinder, Parameter, Solid
        bore = Parameter(5)
        class Knob(Solid):
            diameter = 40
            def build(self):
                return Cylinder(d=self.diameter, h=16) - Cylinder(d=bore, h=20)
        """
      When I load the model file plate.py with
        """
        from cbf import Parameter
        from knob import Knob
        size = Parameter(30)
        model = Knob(diameter=size) + Knob().at(x=100)
        """
      Then every design gets the parameters
        """
        size: 30 mm
        """

  @PARAMETER-08
  Rule: A size of a class can be a parameter, until somebody gives another size

    @cad
    Scenario: Change a size of a class in the program
      # ---
      # description: >-
      #   Builds the file of a part itself. Its sizes are parameters, with the names in the class.
      # ---
      When I load a file with
        """
        from cbf import Box, Parameter, Solid
        class Tray(Solid):
            size = Parameter(60)
            wall = Parameter(3)
            def build(self):
                inside = self.size - 2 * self.wall
                return Box(self.size, self.size, 20) - Box(inside, inside, 30)
        model = Tray()
        """
      Then every design gets the parameters
        """
        size: 60 mm
        wall: 3 mm
        """
      Then in every program there is 1 solid
      And its volume is (60**2 - 54**2)*20 mm3
      Then with size = 80 mm in every program there is 1 solid
      And its volume is (80**2 - 74**2)*20 mm3

    @cad
    Scenario: Link a size to a parameter of the file above
      # ---
      # description: >-
      #   Builds a file that imports the tray. Its parameter has another name than the size. The
      #   size that it does not link is a number.
      # ---
      Given a model file tray.py with
        """
        from cbf import Box, Parameter, Solid
        class Tray(Solid):
            size = Parameter(60)
            wall = Parameter(3)
            def build(self):
                inside = self.size - 2 * self.wall
                return Box(self.size, self.size, 20) - Box(inside, inside, 30)
        model = Tray()
        """
      When I load the model file plate.py with
        """
        from cbf import Parameter
        from tray import Tray
        width = Parameter(50)
        model = Tray(size=width)
        """
      Then every design gets the parameters
        """
        width: 50 mm
        """
      Then in every program there is 1 solid
      And its volume is (50**2 - 44**2)*20 mm3
      Then with width = 80 mm in every program there is 1 solid
      And its volume is (80**2 - 74**2)*20 mm3

    Scenario Outline: A component with a size that is a parameter
      # ---
      # description: >-
      #   Checks the name. A size that follows a parameter is not the same as a number, also when
      #   the number is equal now.
      # ---
      When I load a file with
        """
        from cbf import Box, Parameter, Solid, component
        @component
        class Pin(Solid):
            height = Parameter(20)
            def build(self):
                return Box(5, 5, self.height)
        model = Pin(<sizes>)
        """
      Then the component is called <name>

      Examples:
        | sizes     | name            |
        |           | Pin             |
        | height=20 | Pin (height=20) |
        | height=30 | Pin (height=30) |

    Scenario: Refuse a calculation in a class
      # ---
      # description: >-
      #   Checks a parameter that is calculated with another size. It would keep the size of the
      #   class in Knob(diameter=30).
      # ---
      When I load a file with
        """
        from cbf import Cylinder, Parameter, Solid
        class Knob(Solid):
            diameter = Parameter(40)
            bore = Parameter(diameter / 4)
            def build(self):
                return Cylinder(d=self.diameter, h=16) - Cylinder(d=self.bore, h=20)
        model = Knob()
        """
      Then the file is refused with "A Parameter in a class needs a number."

    Scenario: Refuse two parameters with one name
      # ---
      # description: Checks two classes in one file that both have a size with the same name.
      # ---
      When I load a file with
        """
        from cbf import Box, Cylinder, Parameter, Solid
        class Plate(Solid):
            size = Parameter(40)
            def build(self):
                return Box(self.size, self.size, 5)
        class Post(Solid):
            size = Parameter(10)
            def build(self):
                return Cylinder(d=self.size, h=50)
        model = Plate() + Post()
        """
      Then the file cannot be translated because "model.py:7: The design already has a parameter 'size', from"
