Feature: Revolve

  @REVOLVE-01
  Rule: A revolve turns the drawing once around the x or the y of its sketch

    Scenario: Commands for a ring
      # ---
      # description: >-
      #   Checks how a revolve is written for SolidCraft, and that MitCAD needs the same two
      #   steps.
      # ---
      Given the sketch on Plane.XY
        """
        Circle(d=4).at(x=10)
        """
      When I write sketch.revolve(Axis.Y)
      Then SolidCraft receives
        """
        sketch.create: {plane: {origin: [0, 0, 0], x_dir: [1, 0, 0], y_dir: [0, 1, 0]}}
        sketch.circle.center: {center: [10, 0], diameter: 4}
        sketch.finish: {}
        solid.revolve: {axis: y, profiles: all, operation: new, body_name: Body1, touching: one_body}
        """
      And MitCAD uses sketch, revolve

    @cad
    Scenario Outline: Measure a revolve
      # ---
      # description: >-
      #   Turns a rectangle beside the axis into a ring, and one that touches the axis into a
      #   cylinder. The size shows around which axis of the model it went.
      # ---
      Given the sketch on <plane>
        """
        Rectangle(10, 5).at(x=15, y=2.5)
        """
      And the model sketch.revolve(<axis>)
      Then every backend measures 1 solid
      And it lies between <minimum> and <maximum>
      And its volume is <volume> mm3

      Examples:
        | plane    | axis   | minimum        | maximum      | volume                  |
        | Plane.XZ | Axis.Y | [-20, -20, 0]  | [20, 20, 5]  | pi*(20**2 - 10**2)*5    |
        | Plane.XZ | Axis.X | [10, -5, -5]   | [20, 5, 5]   | pi*5**2*10              |
        | Plane.XY | Axis.Y | [-20, 0, -20]  | [20, 5, 20]  | pi*(20**2 - 10**2)*5    |

    @cad
    Scenario Outline: A revolve with a hole, or in two parts
      # ---
      # description: >-
      #   Checks that a revolve does with a drawing what an extrude does: a hole is cut away, and
      #   shapes that are apart become one solid.
      # ---
      Given the sketch on Plane.XZ
        """
        <drawing>
        """
      And the model sketch.revolve(Axis.Y)
      Then every backend measures 1 solid
      And its volume is <volume> mm3

      Examples:
        | drawing                                             | volume                               |
        | Rectangle(10, 6).at(x=15) - Circle(d=2).at(x=15)    | 2*pi*15*(60 - pi)                    |
        | Rectangle(10, 6).at(x=15) - Circle(d=2).at(x=20)    | pi*300*6 - 2*pi*(20*pi/2 - 2/3)      |
        | Rectangle(10, 6).at(x=5); Rectangle(4, 6).at(x=20)  | pi*10**2*6 + pi*(22**2 - 18**2)*6    |

    @cad
    Scenario: A revolve moves and turns like every solid
      # ---
      # description: >-
      #   Turns a cylinder that was made with a revolve on its side and moves it. Its axis must
      #   go with it.
      # ---
      Given the sketch on Plane.XZ
        """
        Outline(0, 0).right(5).up(20).left(5).close()
        """
      And the model sketch.revolve(Axis.Y).rotate(x=90).move(x=30)
      Then every backend measures 1 solid
      And it lies between [25, -20, -5] and [35, 0, 5]
      And its volume is pi*5**2*20 mm3

  @REVOLVE-02
  Rule: A drawing that crosses the axis is refused

    @cad
    Scenario Outline: Refuse a shape on both sides of the axis
      # ---
      # description: >-
      #   Checks that a shape that crosses the axis is refused, and also a hole that does so.
      # notes: >-
      #   Both programs refuse this themselves. A turn of the one half would lie in the turn of
      #   the other. An author can draw the hole up to the axis, or cut it away in 3D. Each
      #   program says so in its own words, so we only look for the revolve axis.
      # ---
      Given the sketch on Plane.XZ
        """
        <drawing>
        """
      And the model sketch.revolve(Axis.Y)
      Then every backend refuses because the revolve axis

      Examples:
        | drawing                              |
        | Rectangle(10, 6).at(x=3)             |
        | Rectangle(10, 6).at(x=5) - Circle(d=2) |

    Scenario Outline: Refuse an axis that a sketch does not have
      # ---
      # description: >-
      #   Checks that Axis.Z and a text are refused, because a sketch only has an x and a y.
      # ---
      Given the sketch on Plane.XZ
        """
        Circle(d=8).at(x=10)
        """
      When I write sketch.revolve(<axis>)
      Then it is refused because "A sketch turns around its own Axis.X or Axis.Y"

      Examples:
        | axis   |
        | Axis.Z |
        | "Z"    |
