Feature: Intersect

  @INTER-01
  Rule: a & b keeps only the material that both solids have

    Scenario: Commands for a box with round corners
      Given the model Box(20, 20, 20) & Sphere(d=25)
      Then SolidCraft uses solid.box, solid.sphere, solid.combine
      And MitCAD uses box, sphere, combine

    @cad
    Scenario: Measure two boxes that overlap
      Given the model Box(20, 20, 20) & Box(20, 20, 20).move(x=5, y=8)
      Then every backend measures 1 solid
      And it lies between [-5, -2, -10] and [10, 10, 10]
      And its volume is 15*12*20 mm3

    @cad
    Scenario: Three solids keep what all three have
      Given the model Box(10, 10, 10) & Box(10, 10, 10).move(x=2) & Box(10, 10, 10).move(x=-2)
      Then every backend measures 1 solid
      And it lies between [-3, -5, -5] and [3, 5, 5]

    @cad
    Scenario: Keep the parts that lie in one of two joined solids
      Given the model Box(60, 10, 10) & (Box(10, 20, 20).move(x=-20) + Box(10, 20, 20).move(x=20))
      Then the total volume in every backend is 2*10**3 mm3

  @INTER-02
  Rule: Solids that share no material are refused

    @cad
    Scenario Outline: Refuse solids that are apart or only touch
      Given the model Box(10, 10, 10) & Box(10, 10, 10).move(x=<x>)
      Then every backend refuses because intersect

      Examples:
        | x  |
        | 50 |
        | 10 |
