Feature: The shape that you work on

  @THIS-01
  Rule: this is the shape before the dot

    Background:
      Given the shapes
        """
        plate = Box(60, 40, 10)
        rounded = plate.fillet(5, Edges.along(Axis.Z))
        hole = Cylinder(d=12, h=20)
        """

    Scenario Outline: this gives the same model as the name of the shape
      # ---
      # description: >-
      #   Checks that this can take the place of the shape before the dot, also when that is the
      #   result of an earlier step, and together with a face of a named shape.
      # ---
      Given the model <model>
      Then it is the same model as <named>

      Examples:
        | model                                                   | named                                                         |
        | plate.hole(this.front, d=5, depth=8)                    | plate.hole(plate.front, d=5, depth=8)                         |
        | plate.mirror(this.left)                                 | plate.mirror(plate.left)                                      |
        | plate.chamfer(1, Edges.around(this.top))                | plate.chamfer(1, Edges.around(plate.top))                     |
        | rounded.fillet(1, Edges.between(this.side, this.top))   | rounded.fillet(1, Edges.between(rounded.side, rounded.top))   |
        | rounded.fillet(1, Edges.between(this.side, rounded.top)) | rounded.fillet(1, Edges.between(rounded.side, rounded.top))  |

    Scenario Outline: this knows the faces of a drawing
      # ---
      # description: >-
      #   Checks the face of a named segment, and the top of an extrude that goes down.
      # ---
      Given the sketch on Plane.XY
        """
        Outline(0, 0).right(30, name="rim").up(20).left(30).close()
        """
      And the shapes
        """
        block = sketch.extrude(-10)
        """
      And the model block.chamfer(1, Edges.between(<this>))
      Then it is the same model as block.chamfer(1, Edges.between(<named>))

      Examples:
        | this                       | named                        |
        | this.face("rim"), this.top | block.face("rim"), block.top |

    @cad
    Scenario: Round the rim of a drilled plate without naming it again
      # ---
      # description: >-
      #   Measures a choice with this in both programs: the top has four edges and the rim of the
      #   hole.
      # ---
      Given the model plate.hole(this.top, d=12).chamfer(1, Edges.around(this.top))
      Then every backend measures 1 solid
      And its volume is 60*40*9 + 2400 - 100 + 4/3 - pi*6**2*10 - 2*pi*(6*0.5 + 1/6) mm3

    Scenario Outline: Refuse this where it has no such face
      # ---
      # description: >-
      #   Checks that CBF does not guess which shape is meant in a combined solid, and says it when
      #   a shape does not have the face.
      # ---
      When I write <model>
      Then it is refused because "<message>"

      Examples:
        | model                                                 | message                                |
        | (plate - hole).chamfer(1, Edges.around(this.top))     | A combined solid has no top of its own |
        | (plate - hole).hole(this.top, d=5)                    | A combined solid has no top of its own |
        | (plate - hole).mirror(this.left)                      | A combined solid has no left of its own |
        | hole.chamfer(1, Edges.around(this.left))              | A Cylinder has no left                 |
        | hole.chamfer(1, Edges.around(this.face("rim")))       | A Cylinder has no face                 |
        | Sketch(this.top)                                      | there is no shape before the dot       |
        | plate.chamfer(1, Edges.around(this))                  | such as plate.top                      |

    Scenario: The refusal names the line in the model
      # ---
      # description: >-
      #   Makes the choice on an earlier line. The line where it is used is the one to look at.
      # ---
      When I load a file with
        """
        from cbf import Box, Cylinder, Edges, this

        rim = Edges.around(this.top)
        model = (Box(60, 40, 10) - Cylinder(d=8, h=20)).chamfer(1, rim)
        """
      Then the file is refused with "model.py, line 4: A combined solid"
