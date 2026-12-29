Feature: Hole

  @HOLE-01
  Rule: hole drills one or more equal holes, square to a flat face

    Scenario Outline: Commands for a hole
      # ---
      # description: >-
      #   Checks that one command of the program drills all holes, at points on a sketch.
      # ---
      Given the shapes
        """
        plate = Box(60, 40, 10)
        """
      When I write plate.hole(plate.top, d=5, at=<at>)
      Then SolidCraft uses solid.box, sketch.create, <points>, sketch.finish, solid.hole
      And MitCAD uses box, sketch, hole

      Examples:
        | at                 | points                     |
        | (10, 0)            | sketch.point               |
        | [(-10, 0), (10, 0)] | sketch.point, sketch.point |

    @cad
    Scenario Outline: Measure holes
      # ---
      # description: >-
      #   Drills through and with a flat bottom, from the top, the front and the bottom. A hole on the
      #   edge takes away only half.
      # ---
      Given the shapes
        """
        plate = Box(60, 40, 10)
        """
      And the model plate.hole(<hole>)
      Then every backend measures 1 solid
      And it lies between [-30, -20, -5] and [30, 20, 5]
      And its volume is 60*40*10 - <removed> mm3

      Examples:
        | hole                                              | removed         |
        | plate.top, d=8                                    | pi*4**2*10      |
        | plate.top, d=8, at=[(-20, 0), (0, 5), (20, 0)]    | 3*pi*4**2*10    |
        | plate.top, d=8, at=(10, 5), depth=6               | pi*4**2*6       |
        | plate.front, d=4, at=(10, 0)                      | pi*2**2*40      |
        | plate.bottom, d=8, at=[(10, 5), (-10, 5)], depth=6 | 2*pi*4**2*6    |
        | plate.top, d=8, at=(30, 0)                        | pi*4**2*10/2    |

    @cad
    Scenario Outline: The place of a hole is that of a sketch on the face
      # ---
      # description: >-
      #   Cuts the same place away with a sketch on the face, after the hole. Nothing more may be
      #   removed then.
      # ---
      Given the shapes
        """
        plate = Box(60, 40, 10)
        """
      And the sketch on plate.<face>
        """
        Circle(d=4).at(x=12, y=3)
        """
      And the model plate.hole(plate.<face>, d=4, at=(12, 3), depth=6) - sketch.extrude(-6)
      Then every backend measures 1 solid
      And its volume is 60*40*10 - pi*2**2*6 mm3

      Examples:
        | face   |
        | top    |
        | bottom |
        | left   |
        | back   |

    @cad
    Scenario: A hole goes down from the face
      # ---
      # description: >-
      #   Drills through a plate with a roof above it. The hole starts at the plate, so the roof
      #   stays whole.
      # ---
      Given the shapes
        """
        plate = Box(60, 40, 10)
        """
      And the model (plate + Box(60, 40, 10).at(z=20)).hole(plate.top, d=8)
      Then the total volume in every backend is 2*60*40*10 - pi*4**2*10 mm3

    Scenario Outline: Refuse what is no hole
      # ---
      # description: >-
      #   Checks that a mistake is refused when the author writes it.
      # ---
      Given the shapes
        """
        plate = Box(60, 40, 10)
        """
      When I write plate.hole(<hole>)
      Then it is refused because "<reason>"

      Examples:
        | hole                                   | reason                      |
        | Plane.XY, d=5                          | one flat face               |
        | Cylinder(d=9, h=9).side, d=5           | one flat face               |
        | plate.top, d=0                         | d must be greater than 0    |
        | plate.top, d=5, depth=0                | depth must be greater than 0 |
        | plate.top, d=5, at=[]                  | one or more points          |
        | plate.top, d=5, at=[(1, 0), (1, 0)]    | all different               |
        | plate.top, d=5, at=7                   | must be a point             |
        | plate.top, d=5, at=(1, 2, 3)           | must be a point             |

  @HOLE-02
  Rule: head makes room for a screw or a bolt, and is a part of the depth

    @cad
    Scenario Outline: Measure a hole with a head
      # ---
      # description: >-
      #   The cone of 90 degrees from 10 to 5 is 2.5 deep. The depth of a hole that does not go through
      #   starts at the face, so the head is in it.
      # ---
      Given the shapes
        """
        plate = Box(60, 40, 10)
        """
      And the model plate.hole(plate.top, d=5, <options>)
      Then every backend measures 1 solid
      And its volume is 60*40*10 - pi*(<removed>) mm3

      Examples:
        | options                                        | removed                                    |
        | head=Countersink(10)                           | 2.5**2*7.5 + 2.5/3*(25 + 12.5 + 6.25)      |
        | head=Countersink(10), depth=6                  | 2.5**2*3.5 + 2.5/3*(25 + 12.5 + 6.25)      |
        | head=Countersink(10, angle=120), depth=6       | 2.5**2*(6 - 2.5/3**0.5) + 2.5/3**0.5/3*43.75 |
        | head=Counterbore(10, depth=4)                  | 2.5**2*6 + 5**2*4                          |
        | head=Counterbore(10, depth=4), depth=6         | 2.5**2*2 + 5**2*4                          |

    Scenario Outline: Refuse a head that does not fit
      # ---
      # description: >-
      #   Checks that the head is wider than the hole, and not as deep as the hole.
      # ---
      Given the shapes
        """
        plate = Box(60, 40, 10)
        """
      When I write plate.hole(plate.top, d=5, <options>)
      Then it is refused because "<reason>"

      Examples:
        | options                                | reason                     |
        | head=Countersink(5)                    | wider than the hole        |
        | head=Counterbore(4, depth=2)           | wider than the hole        |
        | head=Counterbore(10, depth=6), depth=6 | deeper than its head       |
        | head=Countersink(10), depth=2          | deeper than its head       |
        | head=Countersink(10, angle=180)        | between 0 and 180          |
        | head=10                                | a Countersink or a Counterbore |

  @HOLE-03
  Rule: A hole with a depth has a flat bottom, unless bottom is a DrillPoint

    @cad
    Scenario Outline: Measure the bottom of a hole
      # ---
      # description: >-
      #   MitCAD would make the point of a drill if CBF did not ask for a flat bottom.
      # ---
      Given the shapes
        """
        plate = Box(60, 40, 10)
        """
      And the model plate.hole(plate.top, d=5, depth=6<head>)
      Then every backend measures 1 solid
      And its volume is 60*40*10 - pi*(<removed>) mm3

      Examples:
        | head                                  | removed                               |
        |                                       | 2.5**2*6                              |
        | , head=Counterbore(10, depth=4)       | 2.5**2*2 + 5**2*4                     |

    @cad
    Scenario Outline: Measure the point of a drill
      # ---
      # description: >-
      #   A point of 90 degrees is as deep as half the hole is wide, and a normal one of 118 degrees
      #   is 1.502152 deep here. It comes below the depth, also with a head.
      # ---
      Given the shapes
        """
        plate = Box(60, 40, 10)
        """
      And the model plate.hole(plate.top, d=5, depth=5, bottom=<bottom>)
      Then every backend measures 1 solid
      And its volume is 60*40*10 - pi*(<removed> + 2.5**2*<deep>/3) mm3

      Examples:
        | bottom                                          | removed                               | deep             |
        | DrillPoint()                                    | 2.5**2*5                              | 1.502152         |
        | DrillPoint(60)                                  | 2.5**2*5                              | 2.5*3**0.5       |
        | DrillPoint(90)                                  | 2.5**2*5                              | 2.5              |
        | DrillPoint(135)                                 | 2.5**2*5                              | 2.5*(2**0.5 - 1) |
        | DrillPoint(), head=Counterbore(10, depth=4)     | 2.5**2*1 + 5**2*4                     | 1.502152         |
        | DrillPoint(), head=Countersink(10)              | 2.5**2*2.5 + 2.5/3*(25 + 12.5 + 6.25) | 1.502152         |

    Scenario Outline: Refuse a bottom that is not right
      # ---
      # description: >-
      #   Checks that a point has an angle of a cone, and that a hole that goes through has none.
      # ---
      Given the shapes
        """
        plate = Box(60, 40, 10)
        """
      When I write plate.hole(plate.top, d=5, <options>)
      Then it is refused because "<reason>"

      Examples:
        | options                          | reason                |
        | bottom=DrillPoint()              | bottom needs a depth  |
        | depth=5, bottom=DrillPoint(0)    | between 0 and 180     |
        | depth=5, bottom=DrillPoint(180)  | between 0 and 180     |
        | depth=5, bottom=135              | must be a DrillPoint  |

  @HOLE-04
  Rule: A hole starts on what is left of the face that the author chose

    @cad
    Scenario Outline: Refuse a hole beside the face
      # ---
      # description: >-
      #   Checks a hole beside the plate, and one above a groove. Without a check the programs would
      #   drill the last one, but not equally deep.
      # ---
      Given the shapes
        """
        plate = Box(60, 40, 10)
        """
      And the shapes
        """
        grooved = plate - Box(4, 50, 4).at(z=5)
        """
      When I write <model>
      Then every backend refuses because is not on the face

      Examples:
        | model                                                  |
        | plate.hole(plate.top, d=5, at=(50, 0))                 |
        | plate.hole(plate.top, d=5, at=[(0, 0), (50, 0)])       |
        | grooved.hole(plate.top, d=5, depth=5)                  |

    @cad
    Scenario Outline: Drill in a solid that was changed before
      # ---
      # description: >-
      #   Drills on both sides of a groove, in a face that became one with another, in a face with a
      #   hole, and in shapes that were turned, mirrored and repeated.
      # ---
      Given the shapes
        """
        plate = Box(60, 40, 10)
        """
      And the shapes
        """
        grooved = plate - Box(4, 50, 4).at(z=5)
        wide = plate + Box(60, 40, 10).at(x=60)
        holed = plate.hole(plate.top, d=5, at=(20, 0), depth=5)
        image = holed.mirror(Plane.YZ)
        turned = Box(60, 40, 10).rotate(y=90).at(x=100)
        """
      And the model <model>
      Then the total volume in every backend is <volume> mm3

      Examples:
        | model                                                                | volume                              |
        | grooved.hole(plate.top, d=5, at=[(-20, 0), (20, 0)])                 | 24000 - 4*40*2 - 2*pi*2.5**2*10     |
        | wide.hole(plate.top, d=5, at=(10, 0), depth=5)                       | 48000 - pi*2.5**2*5                 |
        | holed.hole(holed.top, d=5, at=(-20, 0), depth=5)                     | 24000 - 2*pi*2.5**2*5               |
        | holed.hole(holed.right, d=4, depth=5).fillet(2, Edges.along(Axis.Z))        | 24000 - pi*(2.5**2 + 2**2)*5 - (4 - pi)*2**2*10 |
        | image.hole(image.top, d=5, at=(20, 0), depth=5)                      | 24000 - 2*pi*2.5**2*5               |
        | turned.hole(turned.top, d=5, at=(20, 0), depth=5)                    | 24000 - pi*2.5**2*5                 |
        | holed.pattern(Linear(2, x=100))                                      | 48000 - 2*pi*2.5**2*5               |

    @cad
    Scenario: The hole of an image is on the other side
      # ---
      # description: >-
      #   Cuts the place away where the hole of the image must be. Then nothing more is removed.
      # ---
      Given the shapes
        """
        plate = Box(60, 40, 10)
        """
      And the shapes
        """
        holed = plate.hole(plate.top, d=5, at=(20, 5), depth=5)
        """
      And the model holed.mirror(Plane.YZ) - Cylinder(d=5, h=5).at(x=-20, y=5, z=2.5)
      Then every backend measures 1 solid
      And its volume is 24000 - pi*2.5**2*5 mm3

    @cad
    Scenario: Go on after a hole that is wider than the solid
      # ---
      # description: >-
      #   Drills a plate in two pieces, and joins a bar to them. Both pieces must be in the result.
      # ---
      Given the shapes
        """
        plate = Box(60, 40, 10)
        """
      And the model plate.hole(plate.top, d=50) + Box(60, 40, 10).at(z=10)
      Then every backend measures 1 solid
      And its volume is 30408.809775 mm3

  @HOLE-05
  Rule: A Thread takes the place of d, and the program chooses the bore

    @cad
    Scenario Outline: Measure a tapped hole
      # ---
      # description: >-
      #   Each program keeps its own bore when the groove is not drawn. For M6 that is 5 mm in SolidCraft,
      #   and the smallest diameter of the thread in MitCAD.
      # ---
      Given the shapes
        """
        plate = Box(60, 40, 10)
        """
      And the model plate.hole(plate.top, <hole>)
      Then the volume is 24000 - <solidcraft> mm3 in SolidCraft and 24000 - <mitcad> mm3 in MitCAD

      Examples:
        | hole                                          | solidcraft        | mitcad                  |
        | Thread("M6")                                  | pi*2.5**2*10      | pi*2.4587341**2*10      |
        | Thread("M6"), depth=6                         | pi*2.5**2*6       | pi*2.4587341**2*6       |
        | Thread("M6"), at=[(0, 0), (20, 0)]            | pi*2.5**2*20      | pi*2.4587341**2*20      |
        | Thread("M8x1")                                | pi*3.5**2*10      | pi*3.4587341**2*10      |
        | Thread("M6", modeled=True), depth=6           | 136.027385           | 137.743224                 |

    @cad
    Scenario Outline: Measure a modeled thread that goes through
      # ---
      # description: >-
      #   The groove is part of the solid, and both programs draw the same one.
      # ---
      Given the shapes
        """
        plate = Box(60, 40, 10)
        """
      And the shapes
        """
        tapped = plate.hole(plate.top, Thread("M6", modeled=True)<options>)
        """
      And the model <model>
      Then the total volume in every backend is <volume> mm3

      Examples:
        | options                 | model                              | volume            |
        |                         | tapped                             | 24000 - 229.57204   |
        | , head=Countersink(8)   | tapped                             | 24000 - 246.49176   |
        |                         | tapped.mirror(Plane.YZ)            | 24000 - 229.57204   |
        |                         | tapped + Box(60, 40, 10).at(z=10)  | 48000 - 229.57204   |

    @cad
    Scenario: Refuse a thread that is in no standard
      # ---
      # description: >-
      #   The programs know which threads exist, so they refuse this one, with the line of the model.
      # ---
      Given the shapes
        """
        plate = Box(60, 40, 10)
        """
      And the model plate.hole(plate.top, Thread("M6.5"))
      Then every backend refuses because metric thread

    Scenario Outline: Refuse a thread that is not right
      # ---
      # description: >-
      #   Checks that a hole has one size, and that a thread has a metric name.
      # ---
      Given the shapes
        """
        plate = Box(60, 40, 10)
        """
      When I write plate.hole(plate.top<size>)
      Then it is refused because "<reason>"

      Examples:
        | size                     | reason              |
        |                          | either d or a Thread |
        | , Thread("M6"), d=5      | either d or a Thread |
        | , "M6"                   | d=5 or a Thread     |
        | , Thread("6")            | a metric name       |
        | , Thread("1/4-20 UNC")   | a metric name       |
