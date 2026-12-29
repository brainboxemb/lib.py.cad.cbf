Feature: Rectangle

  @RECT-01
  Rule: A rectangle has its center at the origin of the sketch

    @cad
    Scenario: An extruded rectangle is as large as a box
      # ---
      # description: >-
      #   Checks that length goes along x and width along y, around the origin of the sketch, just
      #   as with a box.
      # ---
      Given the sketch on Plane.XY
        """
        Rectangle(60, 40)
        """
      And the model sketch.extrude(10)
      Then every backend measures 1 solid
      And it lies between [-30, -20, 0] and [30, 20, 10]
      And its volume is 60*40*10 mm3

    Scenario: Refuse a width of zero
      # ---
      # description: Checks that a width of zero is refused when the author writes it.
      # ---
      When I write Rectangle(60, 0)
      Then it is refused because width must be greater than 0

  @RECT-02
  Rule: radius makes the four corners of a rectangle round

    @cad
    Scenario: Measure a rectangle with round corners
      # ---
      # description: >-
      #   Checks that the size stays the same and that every corner loses what lies outside its arc.
      # ---
      Given the sketch on Plane.XY
        """
        Rectangle(60, 40, radius=5)
        """
      And the model sketch.extrude(10)
      Then every backend measures 1 solid
      And it lies between [-30, -20, 0] and [30, 20, 10]
      And its volume is 10*(60*40 - (4 - pi)*5**2) mm3

    Scenario Outline: Refuse a radius that does not fit
      # ---
      # description: >-
      #   Checks that both ends of the shorter side cannot be used up by their corners.
      #   Both programs refuse that too.
      # ---
      When I write Rectangle(60, 40, radius=<radius>)
      Then it is refused because "<reason>"

      Examples:
        | radius | reason                               |
        | 0      | greater than 0                       |
        | 20     | less than half the shorter side      |
        | 25     | less than half the shorter side      |
