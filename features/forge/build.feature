Feature: Build a model

  @BUILD-01
  Rule: Building a model gives the size that we expect
    # ---
    # notes: |
    #   The three bores of the cube overlap in the middle. Together they remove
    #   3*pi*r**2*size - 8*sqrt(2)*r**3.
    #
    #   The sphere of csg_cube has radius R = 100/3 and sticks out of the six faces of
    #   the cube. Each cap has height h = R - 25 = 25/3 and volume pi*h**2*(3*R - h)/3.
    #   The bores end inside the sphere.
    #
    #   The volumes of star_knob and wall_hook come from the CBPF catalog. That of star_knob
    #   was calculated apart from any CAD program. That of wall_hook was measured on a STEP
    #   file that an older version of SolidCraft made, so there it only shows that the model
    #   is the same as before.
    # ---

    @cad
    Scenario Outline: Measure an example
      # ---
      # description: >-
      #   Builds the examples from their files in both programs, and compares them with volumes
      #   that we know beforehand. This checks the whole way from a file to a solid.
      # ---
      Given a file loaded from examples/<file>
      Then every backend measures 1 solid
      And it lies between <minimum> and <maximum>
      And its volume is <volume> mm3

      Examples:
        | file                                | minimum         | maximum      | volume |
        | solid/operations/plate.py           | [-30, -20, -5]  | [30, 20, 5]  | 60*40*10 - 2*pi*4**2*10 |
        | solid/operations/flange.py          | [-50, -50, -6]  | [50, 50, 6]  | pi*12*(50**2 - 20**2 - 6*4.5**2) - 6*pi*(2/3*(4.5**2 + 4.5*6.5 + 6.5**2) - 2*4.5**2) |
        | solid/operations/screw_plate.py | [-80, -30, -4] | [80, 30, 4] | 160*60*8 - 8*pi*(2.5**2*8 + (5**3 - 2.5**3)/3 - 2.5**3 + (3**3 - 2.5**3)/3 - 2.5**2*0.5) |
        | solid/operations/countersunk_plate.py | [-80, -50, -9] | [80, 50, 9] | 160*100*18 - 6*pi*(10**2*17 + (10**2 + 10*11 + 11**2)/3) |
        | solid/operations/motor_plate.py     | [-30, -30, 0]   | [30, 30, 10] | 60*60*10 - pi*(7**2*5 + 11**2*5) - 4*pi*(2.25**2*7.75 + 2.25/3*(4.5**2 + 4.5*2.25 + 2.25**2)) - 2*pi*1.5**2*8 |
        | solid/operations/small_case.py      | [-45, -30, 0]   | [45, 30, 30] | 30*(5400 - (4 - pi)*25) - 28*(86*56 - (4 - pi)*9) - 65 - 2*pi + 4*pi*(3.5**2*6 - 1.25**2*5) - 20*2*8 |
        | solid/operations/plinth.py          | [-30, -20, -6]  | [30, 20, 24] | 60*40*6 + 24/6*(60*40 + 44*28 + 104*68) - pi*20/3*(6**2 + 6*(6 + 20*tan(pi/90)) + (6 + 20*tan(pi/90))**2) |
        | solid/operations/clamp_halves.py    | [-20, -25, -15] | [20, 25, 35] | 40*50*30 - pi*10**2*40 - 2*pi*2.5**2*30 |
        | solid/operations/drawer_knob.py     | [-20, -10, 0]   | [20, 10, 23] | pi*6**2*15 + 2/3*pi*20*10*8 |
        | sketch/duct.py                      | [-45, -25, -3]  | [45, 25, 40] | 3*(90*50 - 56*36 - 2*pi*2**2) + 40/6*(60*40 + 30*30 + 90*70 - 56*36 - 26*26 - 82*62) |
        | solid/placement/tilted_hole.py      | [-30, -20, -5]  | [30, 20, 5]  | 60*40*10 - pi*4**2*10/(3**0.5/2) |
        | solid/shapes/posts.py               | [-40, -25, 0]   | [40, 25, 26] | 80*50*6 + 4*(20*pi*(6**2 - 2.5**2) - pi*(6 - 1/3)) + 10*pi*(10**2 - 4**2) |
        | solid/shapes/lamp_foot.py           | [-40, -40, 0]   | [40, 40, 38] | pi*8*(40**2 - 5**2) + pi*30*(12**2 - 5**2) - pi*(2*12**2 - 2/3*(12**2 + 12*10 + 10**2)) |
        | solid/placement/clevis.py           | [-40, -15, -3]  | [40, 15, 30] | 2*(40*30*6 + 6*30*27 - pi*3**2*6 - pi*4**2*6) |
        | solid/operations/cube_with_bores.py | [-25, -25, -25] | [25, 25, 25] | 50**3 - (3*pi*10**2*50 - 8*2**0.5*10**3) |
        | complete/csg_cube.py                | [-25, -25, -25] | [25, 25, 25] | 4/3*pi*(100/3)**3 - 2*pi*(25/3)**2*(100 - 25/3) - (3*pi*(50/3)**2*50 - 8*2**0.5*(50/3)**3) |
        | sketch/nut_plate.py                 | [-40, -20, 0]   | [40, 20, 6]  | 6*(80*40 - (4 - pi)*6**2 - 6*6.5**2/3**0.5 - 2*(12*6 + pi*3**2)) |
        | sketch/oval_flange.py               | [-45, -25, 0]   | [45, 25, 8]  | 8*pi*(45*25 - 15**2 - 2*4**2) |
        | sketch/vent_panel.py                | [-50, -30, 0]   | [50, 30, 3]  | 3*(100*60 - 5*60*4 - 4*pi*2**2) |
        | complete/mft_top.py                 | [-402.5, -277.5, 0] | [402.5, 277.5, 18] | (805*555 - 4*30*30/2)*18 - 46*pi*(100*17 + 331/3) - 8*((80*24 + 144*pi)*17 + 80*24 + 80 + pi*469/3) |
        | sketch/rail_openings.py             | [-25, 0, 0]     | [25, 250, 2] | 2*(50*250 - 5*pi*6.25**2 - 3*25*10) |
        | sketch/name_plate.py                | [-40, -15, -2]  | [40, 15, 3]  | 80*30*4 + (100*1743451 - 36*908418.5)/1409**2 |
        | sketch/stepped_pin.py               | [-9, -9, 0]     | [9, 9, 26]   | pi*(25*19 + 61/3 + 81*3 + 36*3 + 2*6*pi*9/4 + 2/3*27) |
        | complete/star_knob.py               | [-27, -25.141025641025642, 0] | [27, 25.141025641025642, 35] | 41762.77783307838 |
        | complete/wall_hook.py               | [0, -7.5, 0]    | [32, 7.5, 57] | 10142.262488640554 |
        | solid/shapes/all_shapes.py          | [-70, -14, 0]   | [79, 14, 20] | 20**3 + pi*10**2*20 + pi*20/3*(10**2 + 10*5 + 5**2) + 4/3*pi*10**3 + 2*pi**2*10*4**2 |

    @cad
    Scenario: Measure the example with components
      # ---
      # description: >-
      #   Builds a table with four equal legs. The programs measure every leg at its own place.
      # ---
      Given a file loaded from examples/component/table.py
      Then every backend measures 5 solids
      And together they lie between [-400, -200, 0] and [400, 200, 420]
      And the total volume is 800*400*20 - (4 - pi)*30**2*20 + 4*pi*20**2*400 mm3

    @cad
    Scenario: Measure the example with a compensation
      # ---
      # description: >-
      #   Builds a pin of 10 in a hole with 0.2 of room, both corrected by 0.1 for each side.
      # ---
      Given a file loaded from examples/component/pin_and_plate.py
      Then every backend measures 2 solids
      And the total volume is pi*4.9**2*20 + 30*30*5 - pi*5.3**2*5 mm3

    @cad
    Scenario: Measure the example with a slide
      # ---
      # description: >-
      #   Builds a coupler with rails and one with grooves, each with its clamp halfway on it.
      # notes: >-
      #   There is 48 mm of rail, and 56 mm of groove. How a corner counts is with DOVETAIL-03.
      # ---
      Given a file loaded from examples/component/clamp_slides.py
      Then every backend measures 4 solids
      And the total volume is 20*80*(3 + 5) + 16*16*(6 + 4) + 48*(12*2 - 1.2**2 + 2*0.04*(1/tan(pi/8) - 3*pi/8 - tan(pi/8) + pi/8 - 1 + pi/4)) - 56*(12.4*2.2 - (1.2 - 0.2*tan(pi/8))**2 + 2*0.04*(1/tan(pi/8) - 3*pi/8) - 2*0.16*(tan(pi/8) - pi/8 + 1 - pi/4)) mm3

    @cad
    Scenario: Measure the example with a component class
      # ---
      # description: >-
      #   Builds a panel with three knobs of one class, of which one has a wider bore.
      # ---
      Given a file loaded from examples/component/panel.py
      Then every backend measures 4 solids
      And together they lie between [-80, -30, 0] and [80, 30, 22]
      And the total volume is 160*60*6 + pi*16*(2*(15**2 - 5**2) + 15**2 - 6**2) mm3

    @cad
    Scenario: Measure the example with parameters
      # ---
      # description: >-
      #   Builds a cover of 100 mm long, so with four holes.
      # ---
      Given a file loaded from examples/parameter/rail_cover.py
      Then every backend measures 1 solid
      And it lies between [-50, -20, 0] and [50, 20, 20]
      And its volume is 100*40*20 - 94*34*17 - 4*pi*2.25**2*3 mm3

    @cad
    Scenario: Measure the example with steps that are repeated
      # ---
      # description: >-
      #   Builds a strip with four holes, each with a chamfer. The strip is as long as the holes need.
      # ---
      Given a file loaded from examples/parameter/hole_row.py
      Then every backend measures 1 solid
      And it lies between [-40, -10, -2.5] and [40, 10, 2.5]
      And its volume is 80*20*5 - 4*(pi*3**2*5 + pi*(37/3 - 9)) mm3

    @cad
    Scenario: Measure the example with configurations
      # ---
      # description: >-
      #   Builds a spacer, of which the design shows the size for M4.
      # ---
      Given a file loaded from examples/parameter/spacer.py
      Then every backend measures 1 solid
      And it lies between [-4.5, -4.5, -5] and [4.5, 4.5, 5]
      And its volume is pi*(4.5**2 - 2.25**2)*10 mm3

    @cad
    Scenario Outline: Measure the examples with parameters in a class
      # ---
      # description: >-
      #   Builds the tray itself, and the file above it, of which the design shows the small one.
      # ---
      Given a file loaded from examples/parameter/<file>
      Then every backend measures 1 solid
      And its volume is <volume> mm3

      Examples:
        | file     | volume                |
        | tray.py  | 60**2*20 - 54**2*17   |
        | trays.py | 40**2*20 - 34**2*17   |

    @cad
    Scenario: Measure the example with materials
      # ---
      # description: >-
      #   Builds a stool with a wooden seat and three steel legs, and measures what they weigh.
      # ---
      Given a file loaded from examples/component/stool.py
      Then every backend measures 4 solids
      And the total mass is (pi*150**2*30*0.75 + 3*pi*12.5**2*420*7.85)/1000 g

  @BUILD-03
  Rule: Building warns when an operation makes a solid fall apart

    @cad
    Scenario Outline: Warn with the number of pieces and still build
      # ---
      # description: >-
      #   Checks that the warning gives the number of loose pieces after the cut, also when a
      #   solid had loose pieces before it.
      # ---
      Given the model <model>
      Then every backend warns about <count> pieces

      Examples:
        | model                                                                             | count |
        | Box(60, 10, 10) - Box(20, 20, 20)                                                 | 2     |
        | Box(60, 10, 10).hole(Box(60, 10, 10).top, d=20)                                   | 2     |
        | Box(60, 10, 10) - Box(5, 20, 20).move(x=-10) - Box(5, 20, 20).move(x=10)          | 3     |
        | Box(60, 10, 10) + Box(10, 10, 10).move(z=10) - Box(20, 20, 60)                    | 2     |
        | Box(60, 10, 10) - Box(20, 20, 20) + Box(30, 5, 5)                                 | 2     |
        | Box(10, 10, 10).move(x=-20) + Box(10, 10, 10).move(x=20) - Box(2, 20, 20).move(x=20) | 3  |

    @cad
    Scenario Outline: Do not warn when nothing falls apart
      # ---
      # description: >-
      #   Checks that a normal hole, or a solid that was made of loose parts on purpose, gives no
      #   warning.
      # notes: >-
      #   MitCAD makes a body of every loose piece after a cut, also when the cut splits
      #   nothing. So counting the bodies is not enough; we compare with how many there were
      #   before.
      # probes: [PROBE-PIECES-01, PROBE-PIECES-02]
      # ---
      Given the model <model>
      Then every backend warns about 0 pieces

      Examples: One piece
        | model                                                |
        | Box(60, 10, 10) - Cylinder(d=4, h=20)                |
        | Box(60, 10, 10) - Sphere(d=4)                        |
        | Box(60, 10, 10) & Box(20, 20, 20)                    |

      Examples: Pieces that were already loose
        | model                                                                                      |
        | Box(10, 10, 10).move(x=-20) + Box(10, 10, 10).move(x=20)                                   |
        | Box(10, 10, 10).move(x=-20) + Box(10, 10, 10).move(x=20) - Cylinder(d=2, h=20).move(x=20)  |

    @cad
    Scenario: The warning names the line in the model file
      # ---
      # description: >-
      #   Checks that the warning names the line of the cut that caused it, and not the last line
      #   of the model.
      # ---
      When I load a file with
        """
        from cbf import Box

        bar = Box(60, 10, 10)
        gap = Box(20, 20, 20)
        cut = bar - gap
        model = cut + Box(5, 5, 5)
        """
      Then every backend warns about 2 pieces
      And the warning names line 5 of model.py

    @cad
    Scenario: Only SolidCraft tells that an intersection left two legs of a U shape
      # ---
      # description: >-
      #   Keeps only the two legs of a U shape. SolidCraft warns that they are loose, and MitCAD
      #   does not.
      # notes: >-
      #   After an intersection MitCAD keeps one body and does not tell that it has loose
      #   pieces. This difference is known and accepted.
      # architecture: [ARCH-PIECES-01]
      # ---
      Given the model (Box(60, 30, 10) - Box(40, 10, 40).move(x=20)) & Box(20, 60, 60).move(x=20)
      Then SolidCraft warns about 2 pieces
      And MitCAD warns about 0 pieces

  @BUILD-04
  Rule: Every build starts with an empty design

    @cad
    Scenario: Build two models in one session
      # ---
      # description: >-
      #   Builds another model first. Nothing of it may be left in the design of the second.
      # ---
      Given the model Box(10, 10, 10) - Box(5, 5, 20)
      When another model Box(60, 40, 10) was built before in the same session
      Then every backend measures 1 solid
      And its volume is 10**3 - 5*5*10 mm3

  @BUILD-05
  Rule: A refusal of the CAD program names the line in the model file

    @cad
    Scenario Outline: Refuse a shape that is far too small
      # ---
      # description: >-
      #   Checks that the author can see which shape was refused, and not only which command.
      #   The wrong shape is not on the last line of the model.
      # notes: >-
      #   CBF does not know what is too small; each program decides that itself.
      # ---
      When I load a file with
        """
        from cbf import Box, Cylinder, Sphere

        plate = Box(60, 40, 10)
        wrong = <shape>
        model = plate + wrong
        """
      Then every backend refuses because model.py:4:

      Examples:
        | shape                 |
        | Box(1e-9, 10, 10)     |
        | Cylinder(d=1e-9, h=5) |
        | Sphere(d=1e-9)        |

    @cad
    Scenario: Refuse a drawing that crosses the axis
      # ---
      # description: >-
      #   Checks that the error names the line that makes a solid of the drawing. That is
      #   where the drawing meets the axis.
      # ---
      When I load a file with
        """
        from cbf import Axis, Plane, Rectangle, Sketch

        with Sketch(Plane.XZ) as drawing:
            Rectangle(10, 6)
        ring = drawing.revolve(Axis.Y)
        model = ring.move(x=5)
        """
      Then every backend refuses because model.py:5:

  @UNITS-01
  Rule: The numbers in a model have the unit of the backend

    @cad
    Scenario Outline: Build the same model in another unit
      # ---
      # description: >-
      #   Builds an example in another unit and in millimeters. The solid in the saved design
      #   must have the real size of that unit, and what CBF measures must still fit the
      #   numbers in the model. Together the examples have basic shapes, sketches, outlines,
      #   fillets and moved and turned parts, which all hold their lengths in another way.
      # notes: The volume in a saved design is always in mm3.
      # ---
      Given a file loaded from examples/<file>
      Then in <units> every backend saves <factor> times the volume and measures the same

      Examples: Small
        | file                                | units | factor   |
        | solid/placement/tilted_hole.py      | ft    | 304.8**3 |

      @full
      Examples: Large, only in a full check
        | file                                | units | factor   |
        | complete/wall_hook.py               | in    | 25.4**3  |
        | complete/star_knob.py               | in    | 25.4**3  |
        | sketch/port_openings.py             | cm    | 10**3    |

  @UNITS-02
  Rule: An unknown unit is refused

    Scenario: Refuse a unit that the programs do not have
      # ---
      # description: >-
      #   Checks that a wrong unit gives an error at once, before a program starts.
      # ---
      Then every backend refuses the unit inch

  @OPEN-01
  Rule: CBF builds only in a new design of an open program, and leaves the rest as it is
    # ---
    # notes: >-
    #   An open program can hold work of the user. So CBF does not start, close, save or
    #   replace anything there.
    # ---

    @open
    Scenario: Build in a program that you opened yourself
      # ---
      # description: >-
      #   Opens a new design in the window that is on the screen, and lets CBF build there.
      #   The test then measures with its own connection, so that works only when CBF built
      #   in that design and left the connection open. The second build must be refused,
      #   because the design is not new any more.
      # notes: >-
      #   This needs a real window, so it runs only when you ask for it. One small model is
      #   enough: what CBF builds is the same as without a window, and the other scenarios
      #   measure that.
      # probes: [PROBE-OPEN-01, PROBE-OPEN-02]
      # ---
      Given the model Box(60, 40, 10) - Cylinder(d=8, h=20)
      Then CBF builds a solid of 60*40*10 - pi*4**2*10 mm3 in a new design of every open program
      And CBF refuses to build in that design again
