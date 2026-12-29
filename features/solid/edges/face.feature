Feature: The face of a segment

  Background:
    Given the sketch on Plane.XZ
      """
      Outline(0, 0).right(10, name="base").up(20, name="rim").left(10).close()
      """
    And the shapes
      """
      pin = sketch.revolve(Axis.Y)
      block = sketch.extrude(5)
      """

  @FACE-01
  Rule: face gives the face that the segment with that name made

    @cad
    Scenario Outline: Cut off an edge beside a segment
      # ---
      # description: >-
      #   Chooses the lower edge of a pin with two segments, and with all edges around one of
      #   them. It must also work after the pin was moved.
      # notes: >-
      #   The chamfer turns the lowest millimeter of the pin into a cone from radius 9 to 10.
      # ---
      Given the model <pin>.chamfer(1, <edges>)
      Then every backend measures 1 solid
      And its volume is pi*10**2*19 + pi/3*(9**2 + 9*10 + 10**2) mm3

      Examples:
        | pin           | edges                                                                         |
        | pin           | Edges.between(pin.face("base"), pin.face("rim"))                        |
        | pin           | Edges.around(pin.face("base"))                                             |
        | pin.move(x=5) | Edges.between(pin.move(x=5).face("base"), pin.move(x=5).face("rim"))    |

    @cad
    Scenario: Round one upright edge of an extrude
      # ---
      # description: >-
      #   Checks that face works for an extrude too, and only takes the edge between the two
      #   segments.
      # ---
      Given the model block.fillet(2, Edges.between(block.face("base"), block.face("rim")))
      Then every backend measures 1 solid
      And its volume is 10*20*5 - (4 - pi)*5 mm3

    @cad
    Scenario: The wall of an arc
      # ---
      # description: >-
      #   Chooses the edge between the top of half a disc and its arc. MitCAD chooses the id of
      #   an arc itself, so this shows that CBF remembers it.
      # notes: >-
      #   The chamfer takes away a triangle of 1 by 1 mm along half a turn. Its middle lies at
      #   10 - 1/3 mm from the axis.
      # ---
      Given the sketch on Plane.XY
        """
        Outline(10, 0).arc_to(-10, 0, through=(0, 10), name="round").close()
        """
      And the shapes
        """
        half = sketch.extrude(5)
        """
      And the model half.chamfer(1, Edges.between(half.face("round"), half.top))
      Then every backend measures 1 solid
      And its volume is pi*10**2/2*5 - pi*(10 - 1/3)/2 mm3

    @cad
    Scenario: A segment in a hole
      # ---
      # description: >-
      #   Names a segment of an outline that is cut from a plate, and rounds the edge between its
      #   wall and the next one. An inside corner gains material.
      # ---
      Given the sketch on Plane.XY
        """
        Rectangle(60, 40) - Outline(0, 0).right(10, name="low").up(10, name="far").left(10).close()
        """
      And the shapes
        """
        plate = sketch.extrude(5)
        """
      And the model plate.fillet(2, Edges.between(plate.face("low"), plate.face("far")))
      Then every backend measures 1 solid
      And its volume is (60*40 - 100)*5 + (4 - pi)*5 mm3

    Scenario Outline: Refuse a name that is not there, or not certain
      # ---
      # description: >-
      #   Checks that an unknown name is refused with the names that there are, that a name on
      #   two segments is refused, and that a combined solid has no segments of its own.
      # ---
      Given the sketch on Plane.XY
        """
        side = Outline(0, 0).right(10, name="base").up(20, name="rim").close()
        <second>
        """
      And the shapes
        """
        both = sketch.extrude(5)
        """
      When I write <solid>.face("<name>")
      Then it is refused because "<reason>"

      Examples:
        | second          | solid      | name | reason                                                             |
        | Circle(d=1)     | both       | rem  | This sketch has no segment with the name 'rem'. Names: base, rim.  |
        | side.move(x=20) | both       | rim  | This sketch has 2 segments with the name 'rim'                     |
        | Circle(d=1)     | (both + pin) | rim | A combined solid has no face of its own                        |
