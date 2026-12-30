Feature: Text

  The expected sizes come from the outlines of the font Liberation Sans, in which a capital is 1409
  high. With a height of 14.09, one unit of the font is 0.01 mm.

  @TEXT-01
  Rule: A text has its middle at the origin, and height is that of a capital

    Scenario: Commands for a text
      # ---
      # description: Checks that each program makes the letters itself, with its own command.
      # ---
      Given the sketch on Plane.XY
        """
        Text("CBF 8", height=10)
        """
      When I write sketch.extrude(1)
      Then SolidCraft uses sketch.create, sketch.text, sketch.finish, solid.extrude
      And MitCAD uses sketch, sketch.add_text, extrude

    @cad
    Scenario Outline: Align a text
      # ---
      # description: >-
      #   Checks which end of the text is at the origin. The H is 14.79 wide with the space beside it,
      #   and its ink begins at 1.68 and ends at 13.12.
      # ---
      Given the sketch on Plane.XY
        """
        Text("H", height=14.09<align>)
        """
      And the model sketch.extrude(1)
      Then every backend measures 1 solid
      And it lies between <minimum> and <maximum>
      And its volume is 2*1.91*14.09 + 7.62*1.6 mm3

      Examples:
        | align               | minimum             | maximum           |
        |                     | [-5.715, -7.045, 0] | [5.725, 7.045, 1] |
        | , align=Align.LEFT  | [1.68, -7.045, 0]   | [13.12, 7.045, 1] |
        | , align=Align.RIGHT | [-13.11, -7.045, 0] | [-1.67, 7.045, 1] |

    @cad
    Scenario: Turn a text beside the origin
      # ---
      # description: Turns an H a quarter at x=50, so that it reads upwards.
      # ---
      Given the sketch on Plane.XY
        """
        Text("H", height=14.09).at(x=50).rotate(90)
        """
      And the model sketch.extrude(1)
      Then every backend measures 1 solid
      And it lies between [42.955, -5.715, 0] and [57.045, 5.725, 1]

    @cad
    Scenario: Keep the hole in a letter open
      # ---
      # description: >-
      #   Checks that the hole in a # is no material. The volume is that of its outline without the hole.
      # ---
      Given the sketch on Plane.XY
        """
        Text("#", height=14.09)
        """
      And the model sketch.extrude(1)
      Then every backend measures 1 solid
      And its volume is 49.3323 mm3

    Scenario Outline: Refuse a wrong text
      # ---
      # description: Checks that a mistake is refused before a CAD program starts.
      # ---
      When I write <text>
      Then it is refused because "<reason>"

      Examples:
        | text                                | reason                    |
        | Text("", height=5)                  | text must have letters    |
        | Text("  ", height=5)                | text must have letters    |
        | Text(8, height=5)                   | text must have letters    |
        | Text("one\ntwo", height=5)          | Make a Text for every line |
        | Text("M6", height=0)                | height must be greater than 0 |
        | Text("M6", height=5, align="left")  | such as Align.LEFT        |

  @TEXT-02
  Rule: Without a font, a text is the same in every program and on every computer

    @cad
    Scenario: Measure a word
      # ---
      # description: >-
      #   Checks four letters together. Their area was added up from the outlines of the font.
      # ---
      Given the sketch on Plane.XY
        """
        Text("TILE", height=14.09, align=Align.LEFT)
        """
      And the model sketch.extrude(1)
      Then every backend measures 1 solid
      And its volume is 174.3451 mm3

    @cad
    Scenario: Do not move letters closer together
      # ---
      # description: >-
      #   Measures the ends of AVA. A program could move these letters closer together, and one of
      #   them does that by itself.
      # ---
      Given the sketch on Plane.XY
        """
        Text("AVA", height=14.09, align=Align.LEFT)
        """
      And the model sketch.extrude(1)
      Then every backend measures 1 solid
      And it lies between [0.04, -7.045, 0] and [40.94, 7.045, 1]

  @TEXT-03
  Rule: A text works together with other shapes

    @cad
    Scenario Outline: Draw something else with a text
      # ---
      # description: >-
      #   Checks that the holes in the letters stay as they are when something crosses the text, lies in
      #   a hole, or is cut out. A bar of a crossed I is 1.91 wide.
      # ---
      Given the sketch on Plane.XY
        """
        <shapes>
        """
      And the model sketch.extrude(1)
      Then every backend measures 1 solid
      And its volume is <volume> mm3

      Examples:
        | shapes                                                                      | volume                |
        | Text("I", height=14.09); Text("I", height=14.09).rotate(90)                 | 2*1.91*14.09 - 1.91**2 |
        | Text("#", height=14.09) + Rectangle(1, 1)                                   | 49.3323 + 1           |
        | Text("#", height=14.09); Rectangle(20, 20).at(x=40)                         | 49.3323 + 400         |
        | Text("#", height=14.09).pattern(Linear(3, y=20))                            | 3*49.3323             |
        | (Text("#", height=14.09) + Circle(d=2).at(x=20)).pattern(Linear(3, y=20))   | 3*(49.3323 + pi)      |
        | Text("#", height=14.09).at(y=30).pattern(Circular(4))                       | 4*49.3323             |

    @cad
    Scenario Outline: Raise and engrave a text
      # ---
      # description: Checks a text on a face, to the outside, into the material and through it.
      # ---
      Given the shapes
        """
        plate = Box(40, 20, 5)
        """
      And the sketch on plate.top
        """
        Text("H", height=14.09)
        """
      And the model <model>
      Then every backend measures 1 solid
      And its volume is 40*20*5 <change>*(2*1.91*14.09 + 7.62*1.6) mm3

      Examples:
        | model                                      | change |
        | plate + sketch.extrude(1)                  | + 1    |
        | plate - sketch.extrude(-1)                 | - 1    |
        | plate - sketch.extrude(through_all=True)   | - 5    |

    @cad
    Scenario: Chamfer the top of a text
      # ---
      # description: >-
      #   Checks that top and side of a text can be chosen. The outline of an I is 2*(1.91 + 14.09) long,
      #   and each of its four corners has less to cut off.
      # ---
      Given the sketch on Plane.XY
        """
        Text("I", height=14.09)
        """
      And the shapes
        """
        letter = sketch.extrude(2)
        """
      And the model letter.chamfer(0.3, Edges.around(this.top))
      Then every backend measures 1 solid
      And its volume is 2*1.91*14.09 - (2*(1.91 + 14.09)*0.3**2/2 - 4*0.3**3/3) mm3

    Scenario Outline: Refuse the image of a text on a sketch
      # ---
      # description: >-
      #   Checks that a text is not mirrored on a sketch, because SolidCraft then fills its holes.
      # ---
      When I write <shape>.mirror(Axis.Y)
      Then it is refused because "Extrude the text first"

      Examples:
        | shape                                          |
        | Text("8", height=5)                            |
        | (Rectangle(40, 20) - Text("8", height=5).at(3)) |
        | Text("8", height=5).pattern(Linear(2, x=9))    |

    @cad
    Scenario: Mirror a solid text
      # ---
      # description: Checks that an extruded text does have an image, with its holes.
      # ---
      Given the sketch on Plane.XY
        """
        Text("#", height=14.09, align=Align.LEFT)
        """
      And the model sketch.extrude(1).mirror(Plane.YZ)
      Then every backend measures 1 solid
      And it lies between [-11.29, -7.045, 0] and [-0.09, 6.965, 1]
      And its volume is 49.3323 mm3

  @TEXT-04
  Rule: A letter or a font that is not there is refused

    @cad
    Scenario: A font that is not installed
      # ---
      # description: >-
      #   Checks that no other font takes its place. MitCAD does that by itself.
      # ---
      Given the sketch on Plane.XY
        """
        Text("M6", height=5, font="Nosuchfont")
        """
      And the model sketch.extrude(1)
      Then every backend refuses because Nosuchfont

    @cad
    Scenario: A character that is not in the font
      # ---
      # description: Checks that a character without letters in the font is refused by both.
      # ---
      Given the sketch on Plane.XY
        """
        Text("M中", height=5)
        """
      And the model sketch.extrude(1)
      Then every backend refuses because 中

    Scenario Outline: Refuse a font that cannot be used
      # ---
      # description: Checks what is refused before a CAD program starts.
      # ---
      When I write <text>
      Then it is refused because "<reason>"

      Examples:
        | text                                          | reason                            |
        | Text("M6", height=5, bold=True)               | bold needs a font                 |
        | Text("M6", height=5, font="")                 | font must be a name               |
        | Text("M6", height=5, font="fonts/Arial.ttf")  | the name of an installed font     |
        | Text("reçu", height=5)                        | can make ç without a font         |
