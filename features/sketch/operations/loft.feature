Feature: Loft

  Background:
    Given the sketch foot on Plane.XY
      """
      Rectangle(60, 40)
      """
    And the sketch tip on Plane.XY.offset(30)
      """
      Rectangle(40, 20)
      """

  @LOFT-01
  Rule: A loft goes from the drawing on one sketch to that on another one

    Scenario: Commands for a loft
      # ---
      # description: Checks that both sketches are drawn, and that the program makes the solid.
      # ---
      Given the model foot.loft(tip)
      Then SolidCraft uses sketch.create, sketch.line, sketch.finish, sketch.create, sketch.line, sketch.finish, solid.loft
      And MitCAD uses sketch, sketch, loft

    @cad
    Scenario Outline: Measure a loft
      # ---
      # description: >-
      #   Goes up, goes down, and ends on a plane that faces the other way.
      # notes: >-
      #   A corner goes straight to the other corner. Between rectangles of a x b and c x d the volume
      #   is then h/6*(a*b + c*d + (a + c)*(b + d)).
      # ---
      Given the sketch end on <plane>
        """
        Rectangle(40, 20)
        """
      And the model foot.loft(end)
      Then every backend measures 1 solid
      And it lies between <minimum> and <maximum>
      And its volume is 30/6*(60*40 + 40*20 + 100*60) mm3

      Examples:
        | plane                                       | minimum         | maximum      |
        | Plane.XY.offset(30)                         | [-30, -20, 0]   | [30, 20, 30] |
        | Plane.XY.offset(-30)                        | [-30, -20, -30] | [30, 20, 0]  |
        | Box(9, 9, 9, anchor=Anchor.BOTTOM).at(z=30).bottom | [-30, -20, 0] | [30, 20, 30] |

    @cad
    Scenario Outline: Measure a loft between two shapes of one kind
      # ---
      # description: >-
      #   Goes from a rectangle to a turned one, from a circle to one beside it, and between
      #   rectangles with round corners.
      # ---
      Given the sketch first on Plane.XZ
        """
        <first>
        """
      And the sketch second on Plane.XZ.offset(30)
        """
        <second>
        """
      And the model first.loft(second)
      Then every backend measures 1 solid
      And its volume is <volume> mm3

      Examples:
        | first                       | second                      | volume                                                              |
        | Rectangle(40, 20)           | Rectangle(20, 40)           | 26000                                                               |
        | Circle(d=40)                | Circle(d=20).at(15, 0)      | pi*30/3*(20**2 + 20*10 + 10**2)                                     |
        | Rectangle(40, 40, radius=6) | Rectangle(20, 20, radius=3) | 30/3*(1600 + 800 + 400) - (4 - pi)*30/3*(6**2 + 6*3 + 3**2)         |

    @cad
    Scenario: Cut a loft out of another one
      # ---
      # description: Makes a duct with walls. The hole is a loft of its own.
      # ---
      Given the sketch hole on Plane.XY
        """
        Rectangle(56, 36)
        """
      And the sketch end on Plane.XY.offset(30)
        """
        Rectangle(36, 16)
        """
      And the model foot.loft(tip) - hole.loft(end)
      Then every backend measures 1 solid
      And its volume is 30/6*(60*40 + 40*20 + 100*60) - 30/6*(56*36 + 36*16 + 92*52) mm3

  @LOFT-02
  Rule: A loft needs two parallel sketches with one shape on each

    Scenario Outline: Refuse another plane
      # ---
      # description: >-
      #   Checks a plane that crosses the first one, and the same plane. MitCAD makes a solid without
      #   volume of the last one, and gives no error.
      # probes: [PROBE-LOFT-02]
      # ---
      Given the sketch end on <plane>
        """
        Circle(d=20)
        """
      When I write foot.loft(end)
      Then it is refused because "<message>"

      Examples:
        | plane    | message          |
        | Plane.XZ | must be parallel |
        | Plane.XY | lie in one plane |

    Scenario Outline: Refuse a drawing of more than one shape
      # ---
      # description: Checks two shapes, a hole, a pattern and a text.
      # ---
      Given the sketch end on Plane.XY.offset(30)
        """
        <drawing>
        """
      When I write foot.loft(end)
      Then it is refused because "must have one shape"

      Examples:
        | drawing                                       |
        | Circle(d=9) + Circle(d=9).at(20, 0)           |
        | Rectangle(20, 20) - Circle(d=9)               |
        | Circle(d=9).pattern(Linear(2, x=20))          |
        | Text("M6", height=9)                          |

    Scenario: Refuse something else than a sketch
      # ---
      # description: Gives a solid in place of a sketch.
      # ---
      When I write foot.loft(Box(9, 9, 9))
      Then it is refused because "loft needs another sketch"

  @LOFT-03
  Rule: The bottom is on the first sketch, the top on the other one, and side is all between

    @cad
    Scenario Outline: Drill in both ends
      # ---
      # description: >-
      #   Drills into the solid from the top and from the bottom, of a loft that goes up and one that
      #   goes down.
      # ---
      Given the sketch end on Plane.XY.offset(<distance>)
        """
        Rectangle(40, 20)
        """
      And the model foot.loft(end).hole(this.<face>, d=6, depth=5)
      Then every backend measures 1 solid
      And its volume is 46000 - pi*3**2*5 mm3

      Examples:
        | distance | face   |
        | 30       | top    |
        | 30       | bottom |
        | -30      | top    |
        | -30      | bottom |

    @cad
    Scenario: Choose the wall of a segment with a name
      # ---
      # description: >-
      #   Gives the right side of the first drawing a name, and cuts off the edge under it.
      # notes: >-
      #   The wall leans in by 10 over 20. The chamfer goes 1 along the bottom and 1 along the wall,
      #   and takes away a triangle of 1/2*sin of the angle between them, which is 2/5**0.5.
      # ---
      Given the sketch wedge on Plane.XY
        """
        Outline(0, 0).right(40).up(20, name="end").left(40).close()
        """
      And the sketch short on Plane.XY.offset(20)
        """
        Outline(0, 0).right(30).up(20).left(30).close()
        """
      And the model wedge.loft(short).chamfer(1, Edges.between(this.face("end"), this.bottom))
      Then every backend measures 1 solid
      And its volume is 20*20*35 - 20*(1/2)*2/5**0.5 mm3

    @cad
    Scenario: Open the top of a hollow loft
      # ---
      # description: Hollows a loft with straight walls, so that we know the space inside.
      # ---
      Given the sketch same on Plane.XY.offset(20)
        """
        Rectangle(60, 40)
        """
      And the model foot.loft(same).shell(2, open=this.top)
      Then every backend measures 1 solid
      And its volume is 60*40*20 - 56*36*18 mm3

  @LOFT-04
  Rule: Between shapes of another kind the CAD program finds the way

    @cad
    Scenario: Go from a square to a circle
      # ---
      # description: >-
      #   Holds what each program makes of it. Both are right, but the walls are not the same.
      # probes: [PROBE-LOFT-01, PROBE-LOFT-02]
      # ---
      Given the sketch square on Plane.XY
        """
        Rectangle(40, 40)
        """
      And the sketch round on Plane.XY.offset(30)
        """
        Circle(d=20)
        """
      And the model square.loft(round)
      Then the volume is 26310.543837086116 mm3 in SolidCraft and 26344.12318225304 mm3 in MitCAD
