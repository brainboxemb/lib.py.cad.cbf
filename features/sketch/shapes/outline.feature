Feature: Outline

  @OUTLINE-01
  Rule: An outline is the area inside its segments, whichever way round they go

    Scenario: Commands for an outline
      # ---
      # description: >-
      #   Checks how lines, an arc and a round corner are written for SolidCraft, and that
      #   MitCAD needs a command for each of them too.
      # notes: >-
      #   CBF gives the CAD program three points of the arc and the radius of the corner. It
      #   does not calculate the arcs itself.
      # architecture: [ARCH-SKETCH-01]
      # ---
      Given the sketch on Plane.XY
        """
        Outline(0, 0).right(20, radius=2).up(10).arc_to(0, 10, through=(10, 20)).close()
        """
      When I write sketch.extrude(5)
      Then SolidCraft uses sketch.create, sketch.line, sketch.line, sketch.arc.three_point, sketch.line, sketch.fillet, sketch.finish, solid.extrude
      And MitCAD uses sketch, sketch.add_line, sketch.add_line, sketch.arc, sketch.add_line, sketch.fillet, extrude

    @cad
    Scenario Outline: Measure an outline
      # ---
      # description: >-
      #   Checks every kind of segment: right, up, left and down in both directions of turning,
      #   line_to and line_by from another start, and arcs with and without a straight line.
      # ---
      Given the sketch on Plane.XY
        """
        <outline>
        """
      And the model sketch.extrude(5)
      Then every backend measures 1 solid
      And it lies between <minimum> and <maximum>
      And its volume is 5*<area> mm3

      Examples:
        | outline                                                                       | minimum       | maximum     | area       |
        | Outline(0, 0).right(30).up(20).left(30).close()                               | [0, 0, 0]     | [30, 20, 5] | 600        |
        | Outline(0, 0).up(20).right(30).down(20).close()                               | [0, 0, 0]     | [30, 20, 5] | 600        |
        | Outline(0, 0).right(30).up(20).left(30).down(20).close()                      | [0, 0, 0]     | [30, 20, 5] | 600        |
        | Outline(5, 5).line_to(15, 5).line_by(0, 10).close()                           | [5, 5, 0]     | [15, 15, 5] | 50         |
        | Outline(-10, 0).arc_to(10, 0, through=(0, 10)).close()                        | [-10, 0, 0]   | [10, 10, 5] | pi*10**2/2 |
        | Outline(-10, 0).arc_to(10, 0, through=(0, -10)).close()                       | [-10, -10, 0] | [10, 0, 5]  | pi*10**2/2 |
        | Outline(-9, 0).arc_to(9, 0, through=(0, 9)).arc_to(-9, 0, through=(0, -9)).close() | [-9, -9, 0] | [9, 9, 5]  | pi*9**2    |

    @cad
    Scenario: Place an outline and cut with it
      # ---
      # description: >-
      #   Cuts a triangle from a plate, after at and rotate. The origin of an outline is the
      #   origin of the sketch, so it turns around the point where at puts that origin.
      # notes: >-
      #   Only the triangle that sticks out below y = -20 is left in the volume when the turn is
      #   wrong, so the volume shows that all of it lies in the plate.
      # ---
      Given the sketch on Plane.XY
        """
        Rectangle(60, 40) - Outline(0, 0).right(20).up(10).close().at(x=25, y=-15).rotate(90)
        """
      And the model sketch.extrude(5)
      Then every backend measures 1 solid
      And its volume is 5*(60*40 - 100) mm3

  @OUTLINE-02
  Rule: A radius makes the corner at the end of a segment round

    @cad
    Scenario Outline: Round corners
      # ---
      # description: >-
      #   Rounds a corner that points out, one that points in, and the corner at the start. The
      #   round at the start belongs to close.
      # notes: >-
      #   A square corner loses (4 - pi)/4*r**2 when it points out, and gains it when it points
      #   in.
      # ---
      Given the sketch on Plane.XY
        """
        <outline>
        """
      And the model sketch.extrude(5)
      Then every backend measures 1 solid
      And its volume is 5*(<sharp> + (4 - pi)/4*(<change>)) mm3

      Examples:
        | outline                                                              | sharp | change        |
        | Outline(0, 0).right(30, radius=2).up(20).left(30).close()            | 600   | -2**2         |
        | Outline(0, 0).right(30, radius=2).up(20).left(30).close(radius=5)    | 600   | -2**2 - 5**2  |
        | Outline(0, 0).right(30).up(5).left(25, radius=3).up(20).left(5).close() | 250 | 3**2          |
        | Outline(0, 0).right(30).up(20).left(30).down(20, radius=5).close()   | 600   | -5**2         |

    @cad
    Scenario: Round the corners between a line and an arc
      # ---
      # description: >-
      #   Rounds both corners of half a disc. The arc of the corner must run on smoothly from
      #   the line and from the big arc.
      # notes: |
      #   The disc has radius R = 10 and the corner r = 2. The middle of the corner lies at
      #   height r and at distance R - r from the middle of the disc, so at x = sqrt(60), at an
      #   angle a = asin(1/4). A corner loses the sector R**2*a/2, without the triangle
      #   sqrt(60)*r/2 and the sector r**2*(pi/2 + a)/2 that stay.
      # ---
      Given the sketch on Plane.XY
        """
        Outline(-10, 0).arc_to(10, 0, through=(0, 10), radius=2).close(radius=2)
        """
      And the model sketch.extrude(5)
      Then every backend measures 1 solid
      And its volume is 5*(50*pi - 2*(50*asin(1/4) - 60**0.5 - 2*(pi/2 + asin(1/4)))) mm3

    @cad
    Scenario: Refuse a radius that does not fit
      # ---
      # description: >-
      #   Checks that a corner that is too large for its lines gives an error with the line in the
      #   model, and no solid with a sharp corner.
      # ---
      Given the sketch on Plane.XY
        """
        Outline(0, 0).right(30, radius=25).up(20).left(30).close()
        """
      And the model sketch.extrude(5)
      Then every backend refuses because radius

  @OUTLINE-03
  Rule: An outline that is not finished or has no area is refused

    Scenario Outline: Refuse an outline that is not right
      # ---
      # description: >-
      #   Checks each mistake: no close, a segment after close, a segment without length, too few
      #   segments, a wrong distance or point, and a name for a line that is not drawn.
      # ---
      When I load a file with
        """
        from cbf import Outline, Plane, Sketch
        with Sketch(Plane.XY) as section:
            Outline(0, 0)<segments>
        model = section.extrude(5)
        """
      Then the file is refused with "<reason>"

      Examples:
        | segments                                          | reason                                   |
        | .right(30).up(20)                                 | model.py:3: This outline is still open   |
        | .right(30).up(20).close().left(5)                 | This outline is closed                   |
        | .right(30).line_to(30, 0)                         | This segment ends where it starts        |
        | .right(30).close()                                | This outline has no area                 |
        | .right(-30)                                       | distance must be greater than 0          |
        | .right(30, radius=0)                              | radius must be greater than 0            |
        | .arc_to(10, 0, through=5)                         | through must be a point, as in (10, 5)   |
        | .right(30).up(20).line_to(0, 0).close(name="end") | close draws no line                      |
