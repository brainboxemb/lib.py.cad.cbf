Feature: Fillet

  Background:
    Given the shapes
      """
      plate = Box(60, 40, 10)
      hole = Cylinder(d=12, h=20)
      rounded = plate.fillet(5, Edges.along(plate, Axis.Z))
      """

  @FILLET-01
  Rule: fillet rounds the chosen edges
    # ---
    # notes: >-
    #   A command holds what the author wrote. The backend looks for those edges just before
    #   it runs the command.
    # ---

    Scenario: Commands for a round rim
      # ---
      # description: >-
      #   Checks how a fillet is written. The command names the edges as the author did, and not
      #   in the names of a program.
      # ---
      Given the model (Box(60, 40, 10) - hole).fillet(1, Edges.between(plate.top, hole.side))
      Then SolidCraft receives
        """
        solid.box: {length: 60, width: 40, height: 10, corner: [-30, -20, -5], operation: new, body_name: Body1}
        solid.cylinder: {diameter: 12, height: 20, base: [0, 0, -10], axis: [0, 0, 1], operation: new, body_name: Body2}
        solid.combine: {operation: cut, target: Body1, tools: [Body2], keep_tools: false}
        solid.fillet: {body: Body1, edges: ["Edges.between(Box.top, Cylinder.side)"], radius: 1, tangent_chain: false}
        """
      And MitCAD uses box, cylinder, combine, fillet

    @cad
    Scenario: Round several choices at once
      # ---
      # description: >-
      #   Checks that one fillet can take several choices together, and that both programs accept
      #   the corner where they meet.
      # ---
      Given the model plate.fillet(2, Edges.along(plate, Axis.X), Edges.between(plate.left, plate.front))
      Then every backend measures 1 solid

    @cad
    Scenario: Round a solid that fell apart
      # ---
      # description: >-
      #   Cuts a plate in two and rounds the four upright edges that the plate had. There are two
      #   edges on each piece, and all four must be round.
      # ---
      Given the model (plate - Box(20, 60, 20)).fillet(2, Edges.along(plate, Axis.Z))
      Then the total volume in every backend is 40*40*10 - (4 - pi)*2**2*10 mm3

  @FILLET-02
  Rule: A wrong radius is refused

    Scenario: Refuse a radius of zero
      # ---
      # description: Checks that a radius of zero is refused when the author writes it.
      # ---
      When I write plate.fillet(0, Edges.around(plate.top))
      Then it is refused because radius must be greater than 0

    @cad
    Scenario: Refuse a radius that does not fit
      # ---
      # description: >-
      #   Checks that a radius that is larger than the plate allows gives an error, and not a
      #   wrong solid.
      # notes: >-
      #   CBF does not calculate which radius fits; the CAD program refuses it. Each program
      #   says so in its own words, so we only look for the word fillet.
      # ---
      Given the model plate.fillet(50, Edges.around(plate.top))
      Then every backend refuses because fillet

  @FILLET-03
  Rule: A fillet that makes a solid larger is refused
    # ---
    # notes: >-
    #   MitCAD can make a wrong solid of a radius that is too large, without an error. A
    #   right fillet never makes the outer sizes larger, so CBF looks at those. This does not
    #   find every wrong solid: a radius of 30 on this plate gives one that is too small.
    # probes: [PROBE-FILLET-02, PROBE-FILLET-03]
    # ---

    @cad
    Scenario: Refuse a wrong solid of MitCAD
      # ---
      # description: >-
      #   Rounds the whole top of a plate with a radius that is larger than the plate is thick.
      #   MitCAD then makes the plate wider without an error, and CBF must notice it.
      # ---
      Given the model plate.fillet(20, Edges.around(plate.top))
      Then MitCAD refuses because it became larger

    @cad
    Scenario: Round an inside corner
      # ---
      # description: >-
      #   Rounds the corner between a plate and a rod on it. That adds material, and must not
      #   be refused, because the outer sizes stay the same.
      # ---
      Given the shapes
        """
        plate = Box(60, 40, 10)
        rod = Cylinder(d=16, h=30).at(z=20)
        """
      And the model (plate + rod).fillet(3, Edges.between(plate.top, rod.side))
      Then every backend measures 1 solid
      And it lies between [-30, -20, -5] and [30, 20, 35]

  @EDGE-06
  Rule: Edges that run on smoothly change only when the model says so
    # ---
    # notes: >-
    #   MitCAD always goes on along a smooth chain, and has no setting to stop it. So it
    #   refuses where SolidCraft can stop.
    # probes: [PROBE-FILLET-01, PROBE-FILLET-02]
    # ---

    @cad
    Scenario: Go on around the whole rim
      # ---
      # description: >-
      #   Chooses one edge of a rim with round corners. With tangent_chain the round must go all
      #   the way around.
      # ---
      Given the model rounded.fillet(1, Edges.between(plate.back, plate.top), tangent_chain=True)
      Then every backend measures 1 solid
      And its volume is 24000 - (4 - pi)*5**2*10 - 160*(1 - pi/4) - 2*pi*(5*(1 - pi/4) - 5/6 + pi/4) mm3

    @cad
    Scenario: Stop at the chosen edge, or refuse
      # ---
      # description: >-
      #   Chooses the same edge without tangent_chain. The rest of the rim must stay as it is, or
      #   the program must refuse.
      # notes: >-
      #   The whole rim would leave 23744.6 mm3.
      # ---
      Given the model rounded.fillet(1, Edges.between(plate.back, plate.top))
      Then SolidCraft leaves more than 23770 mm3
      And MitCAD refuses because MitCAD would also change 7 edges

  @EDGE-07
  Rule: A smooth edge is left alone, and a choice with only smooth edges is refused
    # ---
    # notes: >-
    #   The faces beside a smooth edge run on into each other, so there is nothing to round or
    #   cut off. The CAD program tells which edges are smooth.
    # probes: [PROBE-SMOOTH-01, PROBE-SMOOTH-02]
    # ---

    @cad
    Scenario: Round the edge of an earlier round
      # ---
      # description: >-
      #   Rounds an edge, and then tries to round the edge where that round ends. There is no
      #   corner left there, so it must be refused with a clear message.
      # ---
      Given the shapes
        """
        plate = Box(60, 40, 10)
        smooth = plate.fillet(1, Edges.between(plate.side, plate.top))
        """
      And the model smooth.fillet(0.5, Edges.around(smooth.top))
      Then every backend refuses because is smooth

    @cad
    Scenario: Skip the smooth edges in a choice
      # ---
      # description: >-
      #   Rounds all upright edges of a block. One corner is already round in the sketch, so
      #   only the other three are left to round.
      # ---
      Given the sketch on Plane.XY
        """
        Outline(0, 0).right(30, radius=4).up(20).left(30).close()
        """
      And the shapes
        """
        block = sketch.extrude(10)
        """
      And the model block.fillet(2, Edges.between(block.side, block.side))
      Then every backend measures 1 solid
      And its volume is 10*(600 - (4 - pi)/4*(4**2 + 3*2**2)) mm3
