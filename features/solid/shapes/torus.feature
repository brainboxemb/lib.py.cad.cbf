Feature: Torus

  @TORUS-01
  Rule: A torus is a ring around Z with its center at the origin

    Scenario: A torus along Z is one command
      Given the model Torus(major=30, minor=5).move(x=3)
      Then SolidCraft receives
        """
        solid.torus: {major: 30, minor: 5, center: [3, 0, 0], operation: new, body_name: Body1}
        """
      And MitCAD uses torus

    Scenario: SolidCraft needs one move for a rotated torus
      Given the model Torus(major=30, minor=5).rotate(x=90)
      Then SolidCraft uses solid.torus, solid.move
      And the reason for solid.move is "solid.torus has no direction"
      And MitCAD uses torus

    @cad
    Scenario: Measure a torus
      Given the model Torus(major=30, minor=5)
      Then every backend measures 1 solid
      And it lies between [-35, -35, -5] and [35, 35, 5]
      And its volume is 2*pi**2*30*5**2 mm3

    @cad
    Scenario: Measure a rotated and moved torus
      Given the model Torus(major=30, minor=5).rotate(x=90).move(x=3)
      Then every backend measures 1 solid
      And it lies between [-32, -5, -35] and [38, 5, 35]
      And its volume is 2*pi**2*30*5**2 mm3

  @TORUS-02
  Rule: The ring of a torus is thinner than its radius

    Scenario Outline: Refuse a torus without a hole
      When I write Torus(major=5, minor=<minor>)
      Then it is refused because "minor must be smaller than major"

      Examples:
        | minor |
        | 5     |
        | 6     |
