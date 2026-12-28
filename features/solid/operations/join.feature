Feature: Join

  @JOIN-01
  Rule: a + b is one shape with the material of both

    Scenario: Several shapes become one join
      Given the model Box(60, 40, 10) + Cylinder(d=20, h=30) + Sphere(d=20).move(z=15)
      Then SolidCraft uses solid.box, solid.cylinder, solid.sphere, solid.combine
      And MitCAD uses box, cylinder, sphere, combine

    @cad
    Scenario: Material that both shapes have counts once
      Given the model Box(60, 40, 10) + Cylinder(d=20, h=30)
      Then every backend measures 1 solid
      And it lies between [-30, -20, -15] and [30, 20, 15]
      And its volume is 60*40*10 + pi*10**2*20 mm3

    @cad
    Scenario: Drill a hole through a joined shape
      Given the model Box(60, 40, 10) + Cylinder(d=20, h=30) - Cylinder(d=8, h=40)
      Then every backend measures 1 solid
      And its volume is 60*40*10 + pi*10**2*20 - pi*4**2*30 mm3

    @cad
    Scenario: Move a joined shape
      Given the model (Box(10, 10, 10).move(x=5) + Box(10, 10, 10).move(x=10)).at(x=0)
      Then every backend measures 1 solid
      And it lies between [-5, -5, -5] and [10, 5, 5]

  @JOIN-02
  Rule: Joined shapes do not have to touch

    @cad
    Scenario Outline: Join a box that is apart, or touches with a face or an edge
      Given the model Box(10, 10, 10) + Box(10, 10, 10).move(x=<x>, y=<y>)
      Then every backend measures 1 solid
      And its volume is 2*10**3 mm3

      Examples:
        | x  | y  |
        | 50 | 0  |
        | 10 | 0  |
        | 10 | 10 |

    Scenario: Holes that are joined first are cut in one go
      Given the model Box(60, 40, 10) - (Cylinder(d=8, h=20) + Cylinder(d=8, h=20).move(x=15))
      Then SolidCraft uses solid.box, solid.cylinder, solid.cylinder, solid.combine
      And MitCAD uses box, cylinder, cylinder, combine

    @cad
    Scenario: Cut two joined holes
      Given the model Box(60, 40, 10) - (Cylinder(d=8, h=20) + Cylinder(d=8, h=20).move(x=15))
      Then every backend measures 1 solid
      And its volume is 60*40*10 - 2*pi*4**2*10 mm3

    @cad
    Scenario: Refuse to join a shape that fell apart
      Given the model Box(60, 10, 10) - Box(20, 20, 20) + Box(30, 5, 5)
      Then every backend refuses because it became 2
