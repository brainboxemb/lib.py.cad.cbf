Feature: Split

  Background:
    Given the shapes
      """
      block = Box(60, 40, 20)
      bar = Box(60, 10, 10) - Box(20, 20, 20)
      fork = Box(60, 30, 10) - Box(40, 10, 20).at(x=20)
      clamp = Box(40, 50, 30) - Cylinder(d=20, h=60, axis=Axis.X)
      halves = clamp.split(Plane.XY)
      """

  @SPLIT-01
  Rule: A side is the material on that side of the plane

    Scenario: Commands for a split
      # ---
      # description: Checks that the program splits with its own command.
      # ---
      Given the model block.split(Plane.YZ).positive
      Then SolidCraft uses solid.box, solid.split_body
      And MitCAD uses box, split_body

    @cad
    Scenario Outline: The positive side is the one that the plane faces
      # ---
      # description: >-
      #   Splits a box with each plane, with one beside the middle and with a face of another box,
      #   which faces outward. Then the same for a box that was moved, because the plane is in the
      #   model.
      # ---
      Given the model <model>
      Then every backend measures 1 solid
      And it lies between <minimum> and <maximum>

      Examples:
        | model                                       | minimum         | maximum       |
        | block.split(Plane.XY).positive              | [-30, -20, 0]   | [30, 20, 10]  |
        | block.split(Plane.XZ).positive              | [-30, -20, -10] | [30, 0, 10]   |
        | block.split(Plane.YZ).positive              | [0, -20, -10]   | [30, 20, 10]  |
        | block.split(Plane.YZ).negative              | [-30, -20, -10] | [0, 20, 10]   |
        | block.split(Plane.YZ.offset(20)).positive   | [20, -20, -10]  | [30, 20, 10]  |
        | block.split(Plane.YZ.offset(20)).negative   | [-30, -20, -10] | [20, 20, 10]  |
        | block.split(Box(9, 9, 9).at(x=5.5).left).positive | [-30, -20, -10] | [1, 20, 10] |
        | block.at(x=20).split(Plane.YZ).negative     | [-10, -20, -10] | [0, 20, 10]   |

    @cad
    Scenario: Split under an angle
      # ---
      # description: Splits with the top of a box that was turned by 45 degrees around its middle.
      # notes: That face is 5 from the middle, so it crosses the axis at x = 5*2**0.5.
      # ---
      Given the model block.split(Box(10, 10, 10).rotate(y=45).top).positive
      Then every backend measures 1 solid
      And its volume is 20*40*(30 - 5*2**0.5) mm3

    @cad
    Scenario Outline: Choose one piece of a solid that fell apart
      # ---
      # description: Takes each piece of a bar that was cut in two. The plane is between them.
      # ---
      Given the model bar.split(Plane.YZ).<side>
      Then every backend measures 1 solid
      And its volume is 2000 mm3
      And it lies between <minimum> and <maximum>

      Examples:
        | side     | minimum        | maximum      |
        | positive | [10, -5, -5]   | [30, 5, 5]   |
        | negative | [-30, -5, -5]  | [-10, 5, 5]  |

    @cad
    Scenario Outline: A side can be loose pieces
      # ---
      # description: >-
      #   Splits the bar lengthwise, and takes the side of a fork with two loose legs. Then cuts both
      #   legs, because everything after a split must work on all pieces.
      # ---
      Given the model <model>
      Then the total volume in every backend is <volume> mm3

      Examples:
        | model                                               | volume          |
        | bar.split(Plane.XY).positive                        | 2000            |
        | fork.split(Plane.YZ).positive                       | 6000            |
        | fork.split(Plane.YZ).positive - Box(10, 99, 2)      | 6000 - 2*5*10*2 |

  @SPLIT-02
  Rule: A side is a solid like any other, and is only made when you ask for it

    @cad
    Scenario: Move the halves of a clamp apart
      # ---
      # description: Uses both sides, and moves one of them.
      # ---
      Given the model halves.positive.move(z=20) + halves.negative
      Then every backend measures 1 solid
      And it lies between [-20, -25, -15] and [20, 25, 35]
      And its volume is 40*50*30 - pi*10**2*40 mm3

    @cad
    Scenario Outline: Work on a side
      # ---
      # description: >-
      #   Rounds an edge, drills in a face, mirrors and repeats a side, and splits it again. The faces
      #   keep their names.
      # ---
      Given the model <model>
      Then the total volume in every backend is <volume> mm3

      Examples:
        | model                                                                                   | volume                     |
        | block.split(Plane.YZ).positive.fillet(1, Edges.between(this.top, this.right))            | 24000 - (1 - pi/4)*40      |
        | block.split(Plane.YZ).positive.rotate(z=40).hole(this.top, d=4, at=(10, 0))              | 24000 - pi*2**2*20         |
        | block.split(Plane.YZ.offset(10)).positive.mirror(Plane.YZ)                               | 16000                      |
        | block.split(Plane.XY).positive.pattern(Linear(3, z=20))                                  | 3*24000                    |
        | block.split(Plane.YZ).positive.split(Plane.XZ).negative.split(Plane.XY).positive         | 6000                       |
        | block.split(Plane.YZ).negative.split(Plane.XZ).positive.split(Plane.XY).negative         | 6000                       |
        | block.split(Plane.YZ).positive.scale(2)                                                  | 8*24000                    |

    @cad
    Scenario: In a component only the side that you use counts
      # ---
      # description: Makes a component with one side of a box.
      # ---
      Given the class
        """
        with Component("Half") as half:
            Box(40, 50, 30).split(Plane.XY).positive
        """
      And the model half
      Then every backend measures 1 solid
      And its volume is 30000 mm3

    @cad
    Scenario: Keep both sides as two solids in a component
      # ---
      # description: Uses both sides in a component, and moves one of them.
      # ---
      Given the class
        """
        with Component("Clamp") as both:
            sides = Box(40, 50, 30).split(Plane.XY)
            sides.positive.move(z=20)
            sides.negative
        """
      And the model both
      Then every backend measures 2 solids
      And the total volume in every backend is 60000 mm3

    Scenario Outline: Refuse to use a split as a solid
      # ---
      # description: Checks that the message asks for a side.
      # ---
      When I write <model>
      Then it is refused because "Choose a side first"

      Examples:
        | model                                  |
        | block.split(Plane.XY).move(z=5)        |
        | block.split(Plane.XY).node             |

  @SPLIT-03
  Rule: A plane that does not go through the solid is refused

    @cad
    Scenario Outline: The plane misses the solid
      # ---
      # description: >-
      #   Splits beside the box and exactly along a side. Both sides are refused, also the one with
      #   everything on it.
      # ---
      Given the model block.split(<plane>).<side>
      Then every backend refuses because does not go through the solid

      Examples:
        | plane                   | side     |
        | Plane.YZ.offset(50)     | positive |
        | Plane.YZ.offset(50)     | negative |
        | block.right             | negative |

    Scenario Outline: Refuse something that is not a plane
      # ---
      # description: Checks that a word and a round face give a message at once.
      # ---
      When I write block.split(<plane>)
      Then it is refused because "split needs a plane"

      Examples:
        | plane                         |
        | "YZ"                          |
        | Cylinder(d=8, h=9).side       |
