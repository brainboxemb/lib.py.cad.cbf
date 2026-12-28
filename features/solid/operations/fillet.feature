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

    A command holds what the author wrote. The backend looks for those edges just before it
    runs the command.

    Scenario: Commands for a round rim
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
      Given the model plate.fillet(2, Edges.along(plate, Axis.X), Edges.between(plate.left, plate.front))
      Then every backend measures 1 solid

    @cad
    Scenario: Round a solid that fell apart
      Given the model (plate - Box(20, 60, 20)).fillet(2, Edges.along(plate, Axis.Z))
      Then the total volume in every backend is 40*40*10 - (4 - pi)*2**2*10 mm3

  @FILLET-02
  Rule: A wrong radius is refused

    Scenario: Refuse a radius of zero
      When I write plate.fillet(0, Edges.around(plate.top))
      Then it is refused because radius must be greater than 0

    @cad
    Scenario: Refuse a radius that does not fit
      Given the model plate.fillet(30, Edges.around(plate.top))
      Then every backend refuses because illet

  @EDGE-06
  Rule: Edges that run on smoothly change only when the model says so

    @cad
    Scenario: Go on around the whole rim
      Given the model rounded.fillet(1, Edges.between(plate.back, plate.top), tangent_chain=True)
      Then every backend measures 1 solid
      And its volume is 24000 - (4 - pi)*5**2*10 - 160*(1 - pi/4) - 2*pi*(5*(1 - pi/4) - 5/6 + pi/4) mm3

    @cad
    Scenario: Stop at the chosen edge, or refuse
      The whole rim would leave 23744.6 mm3.

      Given the model rounded.fillet(1, Edges.between(plate.back, plate.top))
      Then SolidCraft leaves more than 23770 mm3
      And MitCAD refuses because MitCAD would also change 7 edges

  @EDGE-07
  Rule: An edge that is already smooth is refused

    @cad
    Scenario: Round the edge of an earlier round
      Given the shapes
        """
        plate = Box(60, 40, 10)
        smooth = plate.fillet(1, Edges.between(plate.side, plate.top))
        """
      And the model smooth.fillet(0.5, Edges.around(smooth.top))
      Then every backend refuses because is smooth
