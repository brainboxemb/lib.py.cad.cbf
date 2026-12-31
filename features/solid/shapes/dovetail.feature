Feature: Dovetail

  @DOVETAIL-01
  Rule: A rail has the sizes that the author gave, and stands on the XY plane along X
    # ---
    # notes: >-
    #   The outline is a rectangle of width x height without two corners at its foot. Each one is a
    #   strip as high as the neck, and a triangle. Both are (height - lip - neck)/tan(angle) wide.
    # ---

    Scenario: Commands for a rail
      # ---
      # description: Checks that a rail is one drawing with a length.
      # ---
      Given the model Dovetail(20, 5, clearance=0.2).rail(30)
      Then SolidCraft uses sketch.create, sketch.line, sketch.line, sketch.line, sketch.line, sketch.finish, solid.extrude
      And MitCAD uses sketch, sketch.add_line, sketch.add_line, sketch.add_line, sketch.add_line, extrude

    @cad
    Scenario Outline: Measure a rail
      # ---
      # description: >-
      #   Changes the angle, the lip and the neck. The clearance does not count for a rail.
      # ---
      Given the model Dovetail(20, 5, clearance=0.2<more>).rail(30)
      Then every backend measures 1 solid
      And it lies between [-15, -10, 0] and [15, 10, 5]
      And its volume is 30*(<area>) mm3

      Examples:
        | more                            | area                       |
        |                                 | 100 - 5*5                  |
        | , angle=60                      | 100 - 5*5/tan(pi/3)        |
        | , lip=1                         | 100 - 4*4                  |
        | , lip=1, neck=1                 | 100 - 3*3 - 2*3*1          |

    @cad
    Scenario Outline: Choose the faces of a rail on a plate
      # ---
      # description: >-
      #   Cuts off the edges around the right end, but not at the foot, because that is no edge any
      #   more. Drills in the top, and puts a rail on an upright side.
      # ---
      Given the shapes
        """
        plate = Box(30, 30, 3, anchor=Anchor.TOP)
        rail = Dovetail(20, 5, clearance=0.2).rail(30)
        """
      And the model <model>
      Then every backend measures 1 solid
      And its volume is <volume> mm3

      Examples:
        | model                                                                  | volume                      |
        | (plate + rail).hole(rail.top, d=3)                                     | 2700 + 2250 - pi*1.5**2*8   |
        | (plate + rail).hole(rail.right, d=3, depth=6, at=(0, 3))               | 2700 + 2250 - pi*1.5**2*6   |
        | (plate + rail).fillet(1, Edges.between(plate.top, rail.side))          | 2700 + 2250 + 2*30*(1/tan(pi/8) - 3*pi/8) |
        | Box(30, 3, 30).at(y=-1.5) + rail.copy().rotate(x=-90, y=90)            | 2700 + 2250                 |

  @DOVETAIL-02
  Rule: A groove is the rail, larger by the clearance square to every wall
    # ---
    # notes: >-
    #   So the groove is a dovetail too, with other sizes. For a clearance c its height is c more. With
    #   a lip its width is 2*c more, and its neck is c*tan(45 - angle/2) shorter. Without a lip the
    #   sharp edge is c/tan(angle) + c/sin(angle) further on each side. The flank keeps its slope.
    # ---

    @cad
    Scenario Outline: Measure a groove
      # ---
      # description: >-
      #   Cuts the groove from a block, for some clearances and outlines.
      # ---
      Given the model Box(30, 40, 12, anchor=Anchor.TOP) - Dovetail(20, 5, <sizes>).groove(30)
      Then every backend measures 1 solid
      And it lies between [-15, -20, -12] and [15, 20, 0]
      And its volume is 30*(40*12 - (<area>)) mm3

      Examples:
        | sizes                                   | area                                                         |
        | clearance=0                             | 100 - 5*5                                                    |
        | clearance=0.2                           | (20 + 0.4 + 0.4*2**0.5)*5.2 - 5.2**2                         |
        | clearance=0.2, angle=60                 | (20 + 0.4/tan(pi/3) + 0.8/3**0.5)*5.2 - 5.2**2/tan(pi/3)     |
        | clearance=0.2, lip=1, neck=1            | 20.4*5.2 - 3*3 - 2*3*(1 - 0.2*tan(pi/8))                     |
        | clearance=0.5, lip=1, neck=1            | 21*5.5 - 3*3 - 2*3*(1 - 0.5*tan(pi/8))                       |

    @cad
    Scenario Outline: The rail fits in its groove
      # ---
      # description: >-
      #   Turns the rail over and joins it to the block with its groove. Material that they share
      #   counts only once, so then the total is less. That happens in the last one only, which goes
      #   0.1 deeper than there is room.
      # notes: >-
      #   A rail with a taper can go 0.2/tan(3 degrees) further, which is 3.8.
      # ---
      Given the shapes
        """
        slide = Dovetail(20, 5, clearance=0.2, <sizes>)
        block = Box(30, 40, 12, anchor=Anchor.TOP)
        """
      And the model block - slide.groove(30) + slide.rail(30).rotate(x=180).move(<way>)
      Then the total volume in every backend is 30*(480 + <rail> - (<groove>)) mm3

      Examples:
        | sizes                  | way    | rail          | groove                                   |
        | lip=0                  | x=0    | 75            | (20.4 + 0.4*2**0.5)*5.2 - 5.2**2         |
        | lip=1, neck=1          | x=0    | 85            | 20.4*5.2 - 3*3 - 2*3*(1 - 0.2*tan(pi/8)) |
        | lip=1, neck=1, taper=3 | x=3.6  | 85            | 20.4*5.2 - 3*3 - 2*3*(1 - 0.2*tan(pi/8)) |
        | lip=0                  | z=-0.3 | 75 - 0.1*19.9 | (20.4 + 0.4*2**0.5)*5.2 - 5.2**2         |

    @cad
    Scenario: Round the edge of a groove
      # ---
      # description: Chooses the two upper edges of a groove by the face of the block beside them.
      # ---
      Given the shapes
        """
        block = Box(30, 40, 12, anchor=Anchor.TOP)
        groove = Dovetail(20, 5, clearance=0).groove(30)
        """
      And the model (block - groove).fillet(1, Edges.between(block.top, groove.side))
      Then every backend measures 1 solid
      And its volume is 30*(40*12 - 75) - 2*30*(1/tan(pi/8) - 3*pi/8) mm3

  @DOVETAIL-03
  Rule: A radius or a chamfer changes every corner, and the room between rail and groove stays the same
    # ---
    # notes: |
    #   A corner where the outline turns by t takes away or adds (tan(t/2) - t/2)*r**2 when it is
    #   round, and d**2*sin(t)/2 when it is cut off.
    #
    #   With a neck and a lip the corners turn by 90, 45, 45 and 90 degrees. The rail has r at the foot,
    #   r + c at the neck, and r at both corners of the lip. The groove has r, r, r + c and r + c.
    #   Without them there are two corners that turn by 135 degrees: the foot and the edge.
    #
    #   A chamfer of the groove around a corner that stands out is c*tan(t/4)/cos(t/2) larger.
    # ---

    @cad
    Scenario Outline: Measure round and cut corners
      # ---
      # description: >-
      #   Measures a rail on a plate, and a groove in a block. The foot adds material to the rail, and
      #   takes it from the block.
      # ---
      Given the shapes
        """
        slide = Dovetail(20, 5, clearance=0.2, <sizes>)
        """
      And the model <model>
      Then every backend measures 1 solid
      And its volume is <volume> mm3

      Examples:
        | sizes                    | model                                                  | volume |
        | radius=0.5               | Box(30, 40, 3, anchor=Anchor.TOP) + slide.rail(30)     | 3600 + 30*75 |
        | radius=0.5               | Box(30, 40, 12, anchor=Anchor.TOP) - slide.groove(30)  | 30*(480 - (20.4 + 0.4*2**0.5)*5.2 + 5.2**2 + 2*(1/tan(pi/8) - 3*pi/8)*(0.7**2 - 0.5**2)) |
        | chamfer=0.5              | Box(30, 40, 3, anchor=Anchor.TOP) + slide.rail(30)     | 3600 + 30*75 |
        | chamfer=0.5              | Box(30, 40, 12, anchor=Anchor.TOP) - slide.groove(30)  | 30*(480 - (20.4 + 0.4*2**0.5)*5.2 + 5.2**2 + 0.5**0.5*((0.5 + 0.2*tan(3*pi/16)*(1 + 1/tan(pi/8)**2)**0.5)**2 - 0.5**2)) |
        | radius=0.4, lip=1, neck=1 | Box(30, 40, 3, anchor=Anchor.TOP) + slide.rail(30)    | 3600 + 30*(85 + 2*(tan(pi/8) - pi/8)*(0.6**2 - 0.4**2)) |
        | radius=0.4, lip=1, neck=1 | Box(30, 40, 12, anchor=Anchor.TOP) - slide.groove(30) | 30*(480 - 20.4*5.2 + 9 + 6*(1 - 0.2*tan(pi/8)) + 2*(tan(pi/8) - pi/8 + 1 - pi/4)*(0.6**2 - 0.4**2)) |

    @cad
    Scenario: A round rail fits in its groove
      # ---
      # description: >-
      #   Cuts the rail from the block that already has its groove. Nothing more may be removed.
      # ---
      Given the shapes
        """
        slide = Dovetail(20, 5, clearance=0.2, radius=0.4, lip=1, neck=1)
        block = Box(30, 40, 12, anchor=Anchor.TOP)
        """
      And the model block - slide.groove(30) - slide.rail(30).rotate(x=180)
      Then every backend measures 1 solid
      And its volume is 30*(480 - 20.4*5.2 + 9 + 6*(1 - 0.2*tan(pi/8)) + 2*(tan(pi/8) - pi/8 + 1 - pi/4)*(0.6**2 - 0.4**2)) mm3

  @DOVETAIL-04
  Rule: Every size of a dovetail can follow a parameter

    @cad
    Scenario: Change the sizes in the program, to and fro
      # ---
      # description: >-
      #   Changes one size after the other in the open design, and back again. The round corners must
      #   stay where they are. Every volume is that of a new groove with those sizes.
      # ---
      When I load a file with
        """
        from cbf import Anchor, Box, Dovetail, Parameter, Type
        width = Parameter(20)
        gap = Parameter(0.2)
        r = Parameter(0.4)
        slope = Parameter(45, Type.ANGLE)
        slide = Dovetail(width, 5, clearance=gap, angle=slope, radius=r, lip=1)
        model = Box(30, 40, 12, anchor=Anchor.TOP) - slide.groove(30)
        """
      Then in every program there is 1 solid
      And its volume is 30*(480 - 20.4*5.2 + (4 - 0.2*tan(pi/8))**2 - 2*(1/tan(pi/8) - 3*pi/8)*0.4**2 + 2*(tan(pi/8) - pi/8 + 1 - pi/4)*(0.4 + 0.2)**2) mm3
      Then with width = 24 mm in every program there is 1 solid
      And its volume is 30*(480 - 24.4*5.2 + (4 - 0.2*tan(pi/8))**2 - 2*(1/tan(pi/8) - 3*pi/8)*0.4**2 + 2*(tan(pi/8) - pi/8 + 1 - pi/4)*(0.4 + 0.2)**2) mm3
      Then with width = 20 mm, r = 0.2 mm in every program there is 1 solid
      And its volume is 30*(480 - 20.4*5.2 + (4 - 0.2*tan(pi/8))**2 - 2*(1/tan(pi/8) - 3*pi/8)*0.2**2 + 2*(tan(pi/8) - pi/8 + 1 - pi/4)*(0.2 + 0.2)**2) mm3
      Then with r = 0.4 mm in every program there is 1 solid
      And its volume is 30*(480 - 20.4*5.2 + (4 - 0.2*tan(pi/8))**2 - 2*(1/tan(pi/8) - 3*pi/8)*0.4**2 + 2*(tan(pi/8) - pi/8 + 1 - pi/4)*(0.4 + 0.2)**2) mm3
      Then with gap = 0.5 mm in every program there is 1 solid
      And its volume is 30*(480 - 21*5.5 + (4 - 0.5*tan(pi/8))**2 - 2*(1/tan(pi/8) - 3*pi/8)*0.4**2 + 2*(tan(pi/8) - pi/8 + 1 - pi/4)*0.9**2) mm3
      Then with gap = 0.2 mm, slope = 60 deg in every program there is 1 solid
      And its volume is 30*(480 - 20.4*5.2 + (4 - 0.2*tan(pi/12))**2/tan(pi/3) - 2*(3**0.5 - pi/3)*0.4**2 + 2*(tan(pi/12) - pi/12 + 1 - pi/4)*0.6**2) mm3
      Then with slope = 45 deg in every program there is 1 solid
      And its volume is 30*(480 - 20.4*5.2 + (4 - 0.2*tan(pi/8))**2 - 2*(1/tan(pi/8) - 3*pi/8)*0.4**2 + 2*(tan(pi/8) - pi/8 + 1 - pi/4)*(0.4 + 0.2)**2) mm3

    @cad
    Scenario Outline: Change how many there are
      # ---
      # description: >-
      #   Repeats a rail with a lead and a groove with an entry, each of which is two solids joined.
      # ---
      When I load a file with
        """
        from cbf import Anchor, Box, Dovetail, Linear, Parameter, Type
        count = Parameter(2, Type.COUNT)
        slide = Dovetail(20, 5, clearance=0.2)
        block = Box(80, 200, 12, anchor=Anchor.TOP)
        model = block <with>.pattern(Linear(count, y=30))
        """
      Then in every program there is 1 solid
      And its volume is 80*200*12 + 2*(<one>) mm3
      Then with count = 3 in every program there is 1 solid
      And its volume is 80*200*12 + 3*(<one>) mm3
      Then with count = 2 in every program there is 1 solid
      And its volume is 80*200*12 + 2*(<one>) mm3

      Examples:
        | with                         | one |
        | + slide.rail(30, lead=1)     | 29*75 + (75 + 4*((19 - 2**0.5)*4.5 - 4.5**2) + (18 - 2*2**0.5)*4 - 4**2)/6 |
        | - slide.groove(30, entry=24) | -30*((20.4 + 0.4*2**0.5)*5.2 - 5.2**2) - 24*20.4*5.2 |

  @DOVETAIL-05
  Rule: A taper makes the right end narrower, a lead helps the rail in, and an entry lets it in from above
    # ---
    # notes: >-
    #   With a lead or a taper the area changes evenly squared along the length, so the volume is
    #   length/6*(first + 4*middle + last). Outlines that are o larger all around have the area
    #   (20 + 2*o + 2*o*2**0.5)*(5 + o) - (5 + o)**2.
    # ---

    @cad
    Scenario Outline: Measure one half of a slide with a taper
      # ---
      # description: >-
      #   Keeps only one half, because the volume of the whole is the same with and without a taper.
      # ---
      Given the shapes
        """
        slide = Dovetail(20, 5, clearance=0, taper=3)
        half = Box(15, 40, 12)
        """
      And the model <model>
      Then every backend measures 1 solid
      And its volume is <volume> mm3

      Examples:
        | model                              | volume                         |
        | slide.rail(30) & half.at(x=-7.5)   | 15*75 + 15**2*5*tan(pi/60)     |
        | slide.rail(30) & half.at(x=7.5)    | 15*75 - 15**2*5*tan(pi/60)     |
        | slide.groove(30) & half.at(x=-7.5) | 15*75 + 15**2*5*tan(pi/60)     |

    @cad
    Scenario Outline: Measure a lead and an entry
      # ---
      # description: >-
      #   Makes the end of the rail smaller, and the end of the groove where it comes in larger. The
      #   entry is a pocket as wide as the rail with its room.
      # ---
      Given the shapes
        """
        slide = Dovetail(20, 5, clearance=0.2)
        block = Box(80, 40, 12, anchor=Anchor.TOP)
        """
      And the model <model>
      Then every backend measures 1 solid
      And its volume is <volume> mm3

      Examples:
        | model                           | volume |
        | slide.rail(30, lead=1)          | 29*75 + (75 + 4*((19 - 2**0.5)*4.5 - 4.5**2) + (18 - 2*2**0.5)*4 - 4**2)/6 |
        | block - slide.groove(30, lead=1) | 80*480 - 29*((20.4 + 0.4*2**0.5)*5.2 - 5.2**2) - ((20.4 + 0.4*2**0.5)*5.2 - 5.2**2 + 4*((21.4 + 1.4*2**0.5)*5.7 - 5.7**2) + (22.4 + 2.4*2**0.5)*6.2 - 6.2**2)/6 |
        | block - slide.groove(30, entry=24) | 80*480 - 30*((20.4 + 0.4*2**0.5)*5.2 - 5.2**2) - 24*20.4*5.2 |

  @DOVETAIL-06
  Rule: Sizes that do not go together are refused, and the message says what fits

    Scenario Outline: Refuse sizes that do not go together
      # ---
      # description: >-
      #   Tries sizes that leave no foot, no slope, or no room for the corners.
      # notes: >-
      #   The slope of a rail of 20 x 5 is 5*sqrt(2) long, and a radius takes tan(67.5) times itself
      #   at each end. So it must be less than 1.46, and a chamfer less than 3.54.
      # ---
      When I write Dovetail(<sizes>).<part>
      Then it is refused because "<message>"

      Examples:
        | sizes                                     | part              | message                                      |
        | 15, 8, clearance=0.2                      | rail(30)          | has nothing left at its foot                 |
        | 20, 5, clearance=0.2, lip=3, neck=2       | rail(30)          | must together be less than its height        |
        | 20, 5, clearance=0.2, radius=2            | rail(30)          | It must be less than 1.46.                   |
        | 20, 5, clearance=0.2, chamfer=4           | rail(30)          | It must be less than 3.54.                   |
        | 20, 5, clearance=2, neck=0.5              | groove(30)        | is too short for a clearance of 2            |
        | 20, 5, clearance=0.2, radius=1, chamfer=1 | rail(30)          | either a radius or a chamfer                 |
        | 20, 5, clearance=-0.1                     | rail(30)          | clearance must be 0 or more                  |
        | 20, 5, clearance=0.2, angle=90            | rail(30)          | angle must be between 0 and 90 degrees       |
        | 20, 5, clearance=0.2, taper=45            | rail(30)          | taper must be less than 45 degrees           |
        | 20, 5, clearance=0.2                      | rail(30, lead=30) | lead must be less than the length            |
        | 20, 5, clearance=0.2, radius=Parameter(0) | rail(30)          | radius follows a parameter that is 0 now     |

  @DOVETAIL-07
  Rule: A compensation moves every wall of the rail inward, and of the groove outward
    # ---
    # notes: >-
    #   An outline of which every wall is o further out has the area (20 + 2*o + 2*o*2**0.5)*(5 + o) -
    #   (5 + o)**2, and with a lip and a neck of 1 it is (20 + 2*o)*(5 + o) - 9 - 6*(1 - o*tan(pi/8)).
    #   With a compensation of 0.1 that is o = -0.1 for the rail, and 0.2 + 0.1 for the groove.
    # ---

    @cad
    Scenario Outline: Measure a rail and a groove with a compensation
      # ---
      # description: >-
      #   Measures both without and with a lip, with a lead and an entry, and with a relative
      #   compensation, which is a part of the width of 20.
      # ---
      Given the shapes
        """
        plain = Dovetail(20, 5, clearance=0.2)
        lip = Dovetail(20, 5, clearance=0.2, lip=1, neck=1)
        block = Box(80, 40, 12, anchor=Anchor.TOP)
        printer = Compensation(0.1)
        """
      And the model <model>
      Then every backend measures 1 solid
      And its volume is <volume> mm3

      Examples:
        | model                                                         | volume |
        | plain.rail(30, compensation=printer)                          | 30*((19.8 - 0.2*2**0.5)*4.9 - 4.9**2) |
        | plain.rail(30, compensation=Compensation(relative=0.005))     | 30*((19.8 - 0.2*2**0.5)*4.9 - 4.9**2) |
        | lip.rail(30, compensation=printer)                            | 30*(19.8*4.9 - 9 - 6*(1 + 0.1*tan(pi/8))) |
        | plain.rail(30, lead=1, compensation=printer)                  | 29*((19.8 - 0.2*2**0.5)*4.9 - 4.9**2) + ((19.8 - 0.2*2**0.5)*4.9 - 4.9**2 + 4*((18.8 - 1.2*2**0.5)*4.4 - 4.4**2) + (17.8 - 2.2*2**0.5)*3.9 - 3.9**2)/6 |
        | block - plain.groove(30, compensation=printer)                | 80*480 - 30*((20.6 + 0.6*2**0.5)*5.3 - 5.3**2) |
        | block - lip.groove(30, compensation=printer)                  | 80*480 - 30*(20.6*5.3 - 9 - 6*(1 - 0.3*tan(pi/8))) |
        | block - plain.groove(30, entry=24, compensation=printer)      | 80*480 - 30*((20.6 + 0.6*2**0.5)*5.3 - 5.3**2) - 24*20.6*5.3 |

    @cad
    Scenario Outline: There is room for the clearance and for both compensations
      # ---
      # description: >-
      #   Turns the rail over and joins it to the block with its groove. Material that they share
      #   counts only once. The room is 0.2 + 0.1 + 0.1, so 0.39 further is free, and 0.5 deeper shares
      #   a strip of 0.1 high.
      # ---
      Given the shapes
        """
        slide = Dovetail(20, 5, clearance=0.2, lip=1, neck=1)
        block = Box(30, 40, 12, anchor=Anchor.TOP)
        printer = Compensation(0.1)
        rail = slide.rail(30, compensation=printer).rotate(x=180)
        """
      And the model block - slide.groove(30, compensation=printer) + rail.move(<way>)
      Then the total volume in every backend is 30*(480 + 19.8*4.9 - 20.6*5.3 - 6*0.4*tan(pi/8) - <shared>) mm3

      Examples:
        | way     | shared   |
        | y=0     | 0        |
        | y=0.39  | 0        |
        | y=-0.39 | 0        |
        | z=-0.39 | 0        |
        | z=-0.5  | 0.1*19.8 |

    @cad
    Scenario: Round corners keep their radius
      # ---
      # description: >-
      #   Cuts the rail from the block that already has its groove. Nothing more may be removed.
      # ---
      Given the shapes
        """
        slide = Dovetail(20, 5, clearance=0.2, radius=0.4, lip=1, neck=1)
        block = Box(30, 40, 12, anchor=Anchor.TOP)
        groove = slide.groove(30, compensation=Compensation(0.1))
        rail = slide.rail(30, compensation=Compensation(0.1))
        """
      And the model block - groove - rail.rotate(x=180)
      Then every backend measures 1 solid
      And its volume is 30*(480 - 20.6*5.3 + 9 + 6*(1 - 0.3*tan(pi/8)) + 2*(tan(pi/8) - pi/8 + 1 - pi/4)*(0.6**2 - 0.4**2)) mm3

    Scenario Outline: Refuse a compensation for which there is no room
      # ---
      # description: Gives more than the neck of the groove or the side of the rail can lose.
      # ---
      When I write Dovetail(12, 2, clearance=0.2, neck=0.1).<part>
      Then it is refused because "<message>"

      Examples:
        | part                                          | message                                                          |
        | groove(9, compensation=Compensation(0.5))     | too short for a clearance of 0.2 and a compensation of 0.5       |
        | rail(9, compensation=Compensation(1.95))      | too short for a compensation of 1.95                             |
        | rail(9, compensation=0.1)                     | compensation must be a Compensation                              |
