Feature: Sphere

  @SPH-01
  Rule: A sphere has its center at the origin

    Scenario: A sphere needs no direction, so a rotated one is one command
      Given the model Sphere(d=20).move(x=5).rotate(x=30)
      Then SolidCraft receives
        """
        solid.sphere: {diameter: 20, center: [5, 0, 0], operation: new, body_name: Body1}
        """
      And MitCAD uses sphere

    @cad
    Scenario: Measure a sphere
      Given the model Sphere(d=20)
      Then every backend measures 1 solid
      And it lies between [-10, -10, -10] and [10, 10, 10]
      And its volume is 4/3*pi*10**3 mm3

  @SPH-02
  Rule: A sphere takes a diameter or a radius

    Scenario: A radius is half a diameter
      Given the model Sphere(r=10)
      Then it is the same model as Sphere(d=20)

    Scenario: Refuse both
      When I write Sphere(d=20, r=10)
      Then it is refused because it needs either d or r
