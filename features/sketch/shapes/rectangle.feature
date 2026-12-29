Feature: Rectangle

  @RECT-01
  Rule: A rectangle has its center at the origin of the sketch

    @cad
    Scenario: An extruded rectangle is as large as a box
      Given the sketch on Plane.XY
        """
        Rectangle(60, 40)
        """
      And the model sketch.extrude(10)
      Then every backend measures 1 solid
      And it lies between [-30, -20, 0] and [30, 20, 10]
      And its volume is 60*40*10 mm3

    Scenario: Refuse a width of zero
      When I write Rectangle(60, 0)
      Then it is refused because width must be greater than 0
