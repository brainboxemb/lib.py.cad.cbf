Feature: Sketch

  @SKETCH-01
  Rule: What you make in the block is drawn, unless you use it in another shape

    Scenario: Separate shapes belong to one sketch
      # ---
      # description: >-
      #   Draws two circles without combining them. Both must be in the same sketch and in the
      #   same extrude.
      # ---
      Given the sketch on Plane.XY
        """
        Circle(d=8).at(x=-15)
        Circle(d=8).at(x=15)
        """
      When I write sketch.extrude(5)
      Then SolidCraft uses sketch.create, sketch.circle.center, sketch.circle.center, sketch.finish, solid.extrude
      And MitCAD uses sketch, extrude

    Scenario: A shape that is used is not drawn itself
      # ---
      # description: >-
      #   Makes a plate and a hole with names, and uses them in a cut. Only the cut may be drawn,
      #   and not also the plate and the hole by themselves.
      # ---
      Given the sketch on Plane.XY
        """
        plate = Rectangle(60, 40)
        hole = Circle(d=8)
        plate - hole - hole.move(x=15)
        """
      When I write sketch.extrude(5)
      Then it is the same model as one drawn with Rectangle(60, 40) - Circle(d=8) - Circle(d=8).at(x=15)

    Scenario Outline: at places the shape itself, and move draws a second one
      # ---
      # description: >-
      #   Writes one line with a circle that is already on the sketch. The drawing shows whether
      #   that circle was changed, or a second one was added.
      # ---
      Given the sketch on Plane.XY
        """
        hole = Circle(d=8)
        <line>
        """
      When I write sketch.extrude(5)
      Then it is the same model as one drawn with <drawing>

      Examples:
        | line                 | drawing                             |
        | hole.at(x=15)        | Circle(d=8).at(x=15)                |
        | hole.rotate(30)      | Circle(d=8).rotate(30)              |
        | hole.move(x=15)      | Circle(d=8) + Circle(d=8).at(x=15)  |
        | hole.copy().at(x=15) | Circle(d=8) + Circle(d=8).at(x=15)  |

    Scenario: Refuse to move a shape that has no name yet
      # ---
      # description: >-
      #   Checks that move directly after a new circle is refused, with the advice to use at.
      # notes: >-
      #   The first circle would stay on the sketch, and the author did not ask for it.
      # ---
      When I load a file with
        """
        from cbf import Circle, Plane, Sketch
        with Sketch(Plane.XY):
            Circle(d=8).move(x=15)
        """
      Then the file is refused with "move draws a second shape. Use at to place this one."

    Scenario Outline: Refuse a sketch that is not right
      # ---
      # description: >-
      #   Checks each mistake with the block: nothing drawn, two sketches open, an extrude too
      #   early, no block at all, and no plane.
      # ---
      When I load a file with
        """
        from cbf import Circle, Plane, Sketch
        <code>
        """
      Then the file is refused with "<reason>"

      Examples:
        | code                                                                      | reason                   |
        | with Sketch(Plane.XY): pass                                               | Nothing is drawn         |
        | with Sketch(Plane.XY) as a, Sketch(Plane.XZ) as b: Circle(d=8)            | Finish the open sketch   |
        | with Sketch(Plane.XY) as a: Circle(d=8); a.extrude(5)                     | after it                 |
        | Sketch(Plane.XY).extrude(5)                                               | Draw in a with block     |
        | Sketch("XY")                                                              | A sketch needs a plane   |

    Scenario: A mistake in a sketch does not leave it open
      # ---
      # description: >-
      #   Makes a mistake in one sketch, catches the error, and draws another sketch after it. The
      #   second must work as usual.
      # notes: >-
      #   Only one sketch can be open. If the first one stayed open after its mistake, the
      #   second would be refused. "no refusal" is what the step says when the file loads
      #   well.
      # ---
      When I load a file with
        """
        from cbf import Circle, InvalidModelError, Plane, Sketch
        try:
            with Sketch(Plane.XY):
                Circle(d=0)
        except InvalidModelError:
            pass
        with Sketch(Plane.XY) as section:
            Circle(d=8)
        model = section.extrude(5)
        """
      Then the file is refused with "no refusal"

  @SKETCH-03
  Rule: A sketch on a flat face lies straight above the origin of the shape

    @cad
    Scenario Outline: Put a block on each face of a box that stands on the origin
      # ---
      # description: >-
      #   Draws a small rectangle beside the middle of every face and extrudes it. The place of
      #   the block shows where x and y of the sketch point on that face.
      # ---
      Given the shapes
        """
        body = Box(20, 30, 40, anchor=Anchor.BOTTOM)
        """
      And the sketch on body.<face>
        """
        Rectangle(2, 4).at(x=5, y=8)
        """
      And the model sketch.extrude(1)
      Then every backend measures 1 solid
      And it lies between <minimum> and <maximum>

      Examples:
        | face   | minimum       | maximum       |
        | top    | [4, 6, 40]    | [6, 10, 41]   |
        | bottom | [4, -10, -1]  | [6, -6, 0]    |
        | front  | [4, -16, 6]   | [6, -15, 10]  |
        | back   | [-6, 15, 6]   | [-4, 16, 10]  |
        | right  | [10, 4, 6]    | [11, 6, 10]   |
        | left   | [-11, -6, 6]  | [-10, -4, 10] |

    @cad
    Scenario Outline: The face moves and turns with the shape
      # ---
      # description: >-
      #   Puts a block on the top of a box that was moved or turned, and of a cylinder along X.
      #   The block must stand on the face where it is now.
      # ---
      Given the shapes
        """
        body = <body>
        """
      And the sketch on body.top
        """
        Rectangle(2, 4).at(x=5)
        """
      And the model body + sketch.extrude(1)
      Then every backend measures 1 solid
      And it lies between <minimum> and <maximum>

      Examples:
        | body                                    | minimum         | maximum       |
        | Box(20, 20, 20).move(z=5)               | [-10, -10, -5]  | [10, 10, 16]  |
        | Box(20, 20, 20).rotate(x=90)            | [-10, -11, -10] | [10, 10, 10]  |
        | Cylinder(d=20, h=20, axis=Axis.X)       | [-10, -10, -10] | [11, 10, 10]  |

    Scenario Outline: Refuse a face that is not flat
      # ---
      # description: >-
      #   Checks that a sketch on the round side of a cylinder is refused, and also on the side of
      #   a box, because those are four faces.
      # ---
      Given the shapes
        """
        body = <body>
        """
      When I write Sketch(body.side)
      Then it is refused because "does not know it as one flat face"

      Examples:
        | body                |
        | Cylinder(d=8, h=20) |
        | Box(20, 20, 20)     |
