Feature: Join

  @JOIN-01
  Rule: a + b is one solid with the material of both

    Scenario: Several solids become one join
      # ---
      # description: >-
      #   Checks that three solids are joined in one command in each program, and not two by two.
      # ---
      Given the model Box(60, 40, 10) + Cylinder(d=20, h=30) + Sphere(d=20).move(z=15)
      Then SolidCraft uses solid.box, solid.cylinder, solid.sphere, solid.combine
      And MitCAD uses box, cylinder, sphere, combine

    @cad
    Scenario: Material that both solids have counts once
      # ---
      # description: >-
      #   Joins a plate and a cylinder that goes through it. The part of the cylinder inside the
      #   plate must not be counted twice.
      # ---
      Given the model Box(60, 40, 10) + Cylinder(d=20, h=30)
      Then every backend measures 1 solid
      And it lies between [-30, -20, -15] and [30, 20, 15]
      And its volume is 60*40*10 + pi*10**2*20 mm3

    @cad
    Scenario: Drill a hole through a joined solid
      # ---
      # description: >-
      #   Checks that a hole goes through all solids that were joined, and not only through the
      #   first.
      # ---
      Given the model Box(60, 40, 10) + Cylinder(d=20, h=30) - Cylinder(d=8, h=40)
      Then every backend measures 1 solid
      And its volume is 60*40*10 + pi*10**2*20 - pi*4**2*30 mm3

    @cad
    Scenario: Move a joined solid
      # ---
      # description: Checks that at places the whole joined solid, by the origin of the first box.
      # ---
      Given the model (Box(10, 10, 10).move(x=5) + Box(10, 10, 10).move(x=10)).at(x=0)
      Then every backend measures 1 solid
      And it lies between [-5, -5, -5] and [10, 5, 5]

  @JOIN-02
  Rule: Joined solids do not have to touch
    # ---
    # notes: >-
    #   The programs do not agree here: MitCAD makes two bodies of solids that do not touch,
    #   and SolidCraft one. The next operation needs one body.
    # probes: [PROBE-COMBINE-01, PROBE-COMBINE-02]
    # ---

    @cad
    Scenario Outline: Join a box that is apart, or touches with a face or an edge
      # ---
      # description: >-
      #   Checks that the result is one solid in both programs, whether the boxes touch or not.
      # ---
      Given the model Box(10, 10, 10) + Box(10, 10, 10).move(x=<x>, y=<y>)
      Then every backend measures 1 solid
      And its volume is 2*10**3 mm3

      Examples:
        | x  | y  |
        | 50 | 0  |
        | 10 | 0  |
        | 10 | 10 |

    Scenario: Holes that are joined first are cut in one go
      # ---
      # description: >-
      #   Checks that joining the holes first costs no extra command: both programs cut with all
      #   tools at once.
      # ---
      Given the model Box(60, 40, 10) - (Cylinder(d=8, h=20) + Cylinder(d=8, h=20).move(x=15))
      Then SolidCraft uses solid.box, solid.cylinder, solid.cylinder, solid.combine
      And MitCAD uses box, cylinder, cylinder, combine

    @cad
    Scenario: Cut two joined holes
      # ---
      # description: >-
      #   Checks that a cut with two joined holes that do not touch really makes both holes.
      # ---
      Given the model Box(60, 40, 10) - (Cylinder(d=8, h=20) + Cylinder(d=8, h=20).move(x=15))
      Then every backend measures 1 solid
      And its volume is 60*40*10 - 2*pi*4**2*10 mm3
