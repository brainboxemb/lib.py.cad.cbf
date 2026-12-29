Feature: Edges around a face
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
      first = Box(20, 20, 10)
      second = Box(20, 20, 10).move(x=20)
      """

  @EDGE-02
  Rule: Edges.around gives every edge of a face, also the rims of its holes

    @cad
    Scenario: Cut off the edges of the top
      # ---
      # description: >-
      #   Checks that all four edges around the top are chosen, with the corners where they meet.
      # ---
      Given the model plate.chamfer(1, Edges.around(plate.top))
      Then every backend measures 1 solid
      And its volume is 60*40*9 + 2400 - 100 + 4/3 mm3

    @cad
    Scenario: Cut off the edges of a top with a hole
      # ---
      # description: Checks that the rim of a hole in the top belongs to the edges of the top.
      # ---
      Given the model (plate - hole).chamfer(1, Edges.around(plate.top))
      Then every backend measures 1 solid
      And its volume is 60*40*9 + 2400 - 100 + 4/3 - pi*6**2*10 - 2*pi*(6*0.5 + 1/6) mm3

    @cad
    Scenario: Cut off the edges of a top that a slot splits
      # ---
      # description: >-
      #   Checks that a top that a slot divides in two still counts as one choice, with the edges
      #   of both parts.
      # ---
      Given the model (plate - Box(10, 60, 10).move(z=5)).chamfer(1, Edges.around(plate.top))
      Then every backend measures 1 solid
      And its volume is 24000 - 10*40*5 - 2*(65 - 4/3) mm3

  @EDGE-05
  Rule: Flush faces that became one count as one face
    # ---
    # notes: >-
    #   Flat faces that touch become one when solids are joined. SolidCraft then forgets one
    #   of the two names, so the author could no longer choose the face by its own shape.
    # probes: [PROBE-EDGE-04]
    # ---

    @cad
    Scenario Outline: Cut off the top edges of two boxes side by side
      # ---
      # description: >-
      #   Joins two boxes with their tops at the same height. Whichever top the author names, the
      #   edges of the whole new top are chosen.
      # ---
      Given the model (first + second).chamfer(1, Edges.around(<box>.top))
      Then every backend measures 1 solid
      And its volume is 40*20*10 - 60 + 4/3 mm3

      Examples:
        | box    |
        | first  |
        | second |

    @cad
    Scenario: Round the upright edges of the second box that are left
      # ---
      # description: >-
      #   Joins two boxes and chooses the upright edges of the second. Only two are left, because
      #   the other two disappeared in the join.
      # ---
      Given the model (first + second).fillet(2, Edges.along(Axis.Z, of=second))
      Then every backend measures 1 solid
      And its volume is 40*20*10 - 2*(1 - pi/4)*2**2*10 mm3

    @cad
    Scenario: A flush face elsewhere is another face
      # ---
      # description: >-
      #   Puts the second box at a distance, at the same height. Its top did not become one with
      #   the first top, so it must stay as it is.
      # ---
      Given the model (first + second.move(x=20)).chamfer(1, Edges.around(first.top))
      Then the total volume in every backend is 2*20*20*10 - 40 + 4/3 mm3

    @cad
    Scenario: Refuse the top of a box when only the flush top beside it is left
      # ---
      # description: >-
      #   Cuts away the top of the second box. The top of the first box is at the same height, but
      #   must not be used in its place.
      # ---
      Given the model (first + (second - Box(20, 20, 5).move(x=20, z=2.5))).chamfer(1, Edges.around(second.top))
      Then every backend refuses because No edge found for Edges.around(Box.top)

    @cad
    Scenario: Round both ends of two cylinders in line
      # ---
      # description: >-
      #   Puts two equal cylinders on top of each other, so that their sides become one. The side
      #   of one of them must then give both ends of the whole.
      # ---
      Given the shapes
        """
        upper = hole.copy().move(z=20)
        """
      And the model (hole + upper).fillet(1, Edges.around(upper.side))
      Then every backend measures 1 solid
      And its volume is pi*6**2*40 - 2*2*pi*(6*(1 - pi/4) - 5/6 + pi/4) mm3

    @cad
    Scenario: A slot splits a face that two boxes share
      # ---
      # description: >-
      #   Makes one top of two boxes, and then a slot exactly where they meet. The top of the
      #   second box is now separate again, and only its edges may be chosen.
      # ---
      Given the model (first + second - Box(4, 40, 4).move(x=20, z=5)).chamfer(1, Edges.around(second.top))
      Then every backend measures 1 solid
      And its volume is 8000 - 4*20*2 - 2*(38 - 4/3) mm3

    @cad
    Scenario: The floor of two pockets that became one
      # ---
      # description: >-
      #   Checks a face that belongs to the tools of a cut. The floors of two pockets that overlap
      #   became one, and the whole floor must be chosen.
      # ---
      Given the model (plate - Box(20, 20, 5).move(z=2.5) - Box(20, 20, 5).move(x=10, z=2.5)).fillet(1, Edges.around(Box(20, 20, 5).move(x=10, z=2.5).bottom))
      Then every backend measures 1 solid
      And its volume is 24000 - 30*20*5 + 100*(1 - pi/4) - 4*(5/3 - pi/2) mm3
