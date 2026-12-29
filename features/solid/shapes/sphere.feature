Feature: Sphere

  @SPH-01
  Rule: A sphere has its center at the origin

    Scenario: A sphere needs no direction, so a rotated one is one command
      # ---
      # description: >-
      #   Checks that turning a sphere adds no command, because a sphere is the same from every
      #   side.
      # ---
      Given the model Sphere(d=20).move(x=5).rotate(x=30)
      Then SolidCraft receives
        """
        solid.sphere: {diameter: 20, center: [5, 0, 0], operation: new, body_name: Body1}
        """
      And MitCAD uses sphere

    @cad
    Scenario: Measure a sphere
      # ---
      # description: Measures a sphere with its center at the origin.
      # ---
      Given the model Sphere(d=20)
      Then every backend measures 1 solid
      And it lies between [-10, -10, -10] and [10, 10, 10]
      And its volume is 4/3*pi*10**3 mm3

  @SPH-02
  Rule: A sphere takes a diameter or a radius

    Scenario: A radius is half a diameter
      # ---
      # description: Checks that r=10 and d=20 give the same sphere.
      # ---
      Given the model Sphere(r=10)
      Then it is the same model as Sphere(d=20)

    Scenario: Refuse both
      # ---
      # description: >-
      #   Checks that CBF does not choose by itself when both a diameter and a radius are given.
      # ---
      When I write Sphere(d=20, r=10)
      Then it is refused because it needs either d or r
