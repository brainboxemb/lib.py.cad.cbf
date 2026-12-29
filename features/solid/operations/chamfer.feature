Feature: Chamfer

  Background:
    Given the shapes
      """
      plate = Box(60, 40, 10)
      """

  @CHAMFER-01
  Rule: chamfer cuts off the chosen edges, equally far on both faces

    Scenario: Commands for a chamfer
      # ---
      # description: >-
      #   Checks how a chamfer is written for each program. It has a distance where a fillet has a
      #   radius.
      # ---
      Given the model plate.chamfer(2, Edges.between(plate.top, plate.right))
      Then SolidCraft receives
        """
        solid.box: {length: 60, width: 40, height: 10, corner: [-30, -20, -5], operation: new, body_name: Body1}
        solid.chamfer: {body: Body1, edges: ["Edges.between(Box.top, Box.right)"], distance: 2, tangent_chain: false}
        """
      And MitCAD receives
        """
        F1: {type: box, corner: [-30, -20], length: 60, width: 40, height: 10, symmetric: false, operation: new_body, participants: [],
             plane: {origin: [0, 0, -5], normal: [0, 0, 1], x_axis: [1, 0, 0]}}
        F2: {type: chamfer, body: F1.b0, edges: ["Edges.between(Box.top, Box.right)"], size: {type: equal_distance, distance: 2}}
        """

    @cad
    Scenario: Measure a chamfer
      # ---
      # description: >-
      #   Checks that the chamfer takes away the same distance on both faces, along the whole
      #   edge.
      # ---
      Given the model plate.chamfer(2, Edges.between(plate.top, plate.right))
      Then every backend measures 1 solid
      And its volume is 60*40*10 - 0.5*2*2*40 mm3

    Scenario: Refuse a distance of zero
      # ---
      # description: Checks that a distance of zero is refused when the author writes it.
      # ---
      When I write plate.chamfer(0, Edges.around(plate.top))
      Then it is refused because distance must be greater than 0
