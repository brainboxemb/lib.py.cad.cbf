Feature: Slot

  @SLOT-01
  Rule: The length of a slot goes over its round ends

    @cad
    Scenario: Measure an extruded slot
      # ---
      # description: >-
      #   Checks that the length is the full length along x, and not the distance between the centers.
      # ---
      Given the sketch on Plane.XY
        """
        Slot(28, 8)
        """
      And the model sketch.extrude(10)
      Then every backend measures 1 solid
      And it lies between [-14, -4, 0] and [14, 4, 10]
      And its volume is 10*(20*8 + pi*4**2) mm3

    @cad
    Scenario: Chamfer the rim of a slot
      # ---
      # description: >-
      #   Checks that the lines and the round ends together are the side of the solid.
      # ---
      Given the sketch on Plane.XY
        """
        Slot(28, 8)
        """
      And the shapes
        """
        key = sketch.extrude(10)
        """
      And the model key.chamfer(1, Edges.between(key.top, key.side))
      Then every backend measures 1 solid
      And its volume is 10*(20*8 + pi*4**2) - (20 + pi*(4 - 1/3)) mm3

    Scenario Outline: Refuse a slot that is not longer than it is wide
      # ---
      # description: >-
      #   Checks that a slot without straight sides is refused, just as both programs do.
      # ---
      When I write Slot(<length>, 8)
      Then it is refused because "greater than the width of the slot"

      Examples:
        | length |
        | 8      |
        | 5      |
