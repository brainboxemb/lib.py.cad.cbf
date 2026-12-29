Feature: Edges between two faces
  # ---
  # notes: >-
  #   A round of radius r along a straight edge takes away (1 - pi/4)*r**2 mm2; a chamfer of 1
  #   mm takes away 0.5 mm2.
  # ---

  Background:
    Given the shapes
      """
      plate = Box(60, 40, 10)
      hole = Cylinder(d=12, h=20)
      left = hole.move(x=-15)
      right = hole.move(x=15)
      rounded = plate.fillet(5, Edges.along(plate, Axis.Z))
      """

  @EDGE-01
  Rule: Edges.between gives the edges where two faces meet

    @cad
    Scenario Outline: Round the rim of a hole, wherever the solid is
      # ---
      # description: >-
      #   Chooses the edge between a face of the plate and a hole. It must work for the top and
      #   the bottom, in both orders, and after the plate was moved and turned.
      # ---
      Given the model <model>
      Then every backend measures 1 solid
      And its volume is 60*40*10 - pi*6**2*10 - 2*pi*(6*(1 - pi/4) + 5/6 - pi/4) mm3

      Examples:
        | model                                                                             |
        | (plate - hole).fillet(1, Edges.between(plate.top, hole.side))                     |
        | (plate - hole).fillet(1, Edges.between(hole.side, plate.bottom))                  |
        | (plate - hole).move(x=5).rotate(x=30).fillet(1, Edges.between(plate.top, hole.side)) |

    @cad
    Scenario: Refuse faces that do not meet
      # ---
      # description: >-
      #   Checks that the top and the bottom, which have no edge together, give an error and not a
      #   fillet that does nothing.
      # ---
      Given the model plate.fillet(1, Edges.between(plate.top, plate.bottom))
      Then every backend refuses because No edge found for Edges.between(Box.top, Box.bottom)

    @cad
    Scenario: Refuse an edge that was cut away
      # ---
      # description: >-
      #   Checks that an edge that existed on the plate, but not any more after the cut, gives an
      #   error.
      # ---
      Given the model (plate - Box(20, 60, 20).move(x=30)).fillet(1, Edges.between(plate.top, plate.right))
      Then every backend refuses because No edge found for Edges.between(Box.top, Box.right)

  @EDGE-04
  Rule: A face belongs to a shape as it is at that moment

    @cad
    Scenario: A moved shape means only that place
      # ---
      # description: >-
      #   Drills two equal holes and chooses the rim of the right one. The left one must stay
      #   sharp.
      # ---
      Given the model (plate - left - right).fillet(1, Edges.between(plate.top, right.side))
      Then every backend measures 1 solid
      And its volume is 24000 - 2*pi*6**2*10 - 2*pi*(6*(1 - pi/4) + 5/6 - pi/4) mm3

    @cad
    Scenario: The side of a rounded box includes its round corners
      # ---
      # description: >-
      #   Rounds the corners of a box and then the edge between its side and its top. The round
      #   must also go along the corners.
      # ---
      Given the model rounded.fillet(1, Edges.between(rounded.side, rounded.top))
      Then every backend measures 1 solid
      And its volume is 24000 - (4 - pi)*5**2*10 - 160*(1 - pi/4) - 2*pi*(5*(1 - pi/4) - 5/6 + pi/4) mm3

    @cad
    Scenario: The side of a rounded box that was moved
      # ---
      # description: >-
      #   Checks the same rim after the rounded box was moved, because the side must then be found
      #   at the new place.
      # ---
      Given the model rounded.move(x=9).fillet(1, Edges.between(rounded.move(x=9).side, rounded.move(x=9).top))
      Then every backend measures 1 solid
      And its volume is 24000 - (4 - pi)*5**2*10 - 160*(1 - pi/4) - 2*pi*(5*(1 - pi/4) - 5/6 + pi/4) mm3

    @cad
    Scenario Outline: Refuse to guess which place is meant
      # ---
      # description: >-
      #   Checks three choices that do not name one place: a hole that is not in the solid, a
      #   plate that was moved, and a part that is there twice.
      # ---
      Given the model <model>
      Then every backend refuses because <reason>

      Examples:
        | model                                                                                | reason                           |
        | (plate - left - right).fillet(1, Edges.between(plate.top, hole.side))                | that is not in this solid        |
        | plate.move(x=5).fillet(1, Edges.around(plate.top))                                   | or not at that place             |
        | ((plate - hole) + (plate - hole).move(x=99)).fillet(1, Edges.between(plate.top, hole.side)) | that is at 2 places in this solid |

    Scenario Outline: Refuse a face that is not there
      # ---
      # description: >-
      #   Checks that each mistake in a choice is refused when the author writes it, with a
      #   message that says what is wrong.
      # ---
      When I write <model>
      Then it is refused because "<message>"

      Examples:
        | model                                              | message                              |
        | plate.fillet(1, Edges.around((plate - hole).top))  | A combined solid has no top of its own |
        | plate.fillet(1, Edges.around(hole.left))           | A Cylinder has no left               |
        | plate.fillet(1, Edges.around(plate))               | such as plate.top                    |
        | plate.fillet(1)                                    | Choose the edges                     |
