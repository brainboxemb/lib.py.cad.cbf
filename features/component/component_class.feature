Feature: Components of a class of your own

  @COMPONENT-06
  Rule: component() makes components of a class of your own

    Scenario Outline: Make a component of a class
      # ---
      # description: >-
      #   Uses component in each way that it can be written. The result is always the same as with a
      #   with block around the solid.
      # ---
      Given I load the model file knob.py with
        """
        from cbf import Component, Cylinder, Solid, component
        <decorator>
        class Knob(Solid):
            bore = 10
            def build(self):
                return Cylinder(d=40, h=16) - Cylinder(d=self.bore, h=20)
        <code>
        model = <model>
        """
      Then the component is called <name>
      And the component holds Cylinder(d=40, h=16) - Cylinder(d=10, h=20)

      Examples:
        | decorator                     | code                                | model  | name      |
        | @component                    | pass                                | Knob() | Knob      |
        | @component()                  | pass                                | Knob() | Knob      |
        | @component(name="Star knob")  | pass                                | Knob() | Star knob |
        | # none                        | Part = component(Knob)              | Part() | Knob      |
        | # none                        | Part = component(Knob, name="Star knob") | Part() | Star knob |
        | @component                    | Part = component(Knob, name="Star knob") | Part() | Star knob |
        | @component(name="Star knob")  | Part = component(Knob)              | Part() | Star knob |

    @cad
    Scenario: An ordinary class is a component
      # ---
      # description: >-
      #   Decorates a class that does not extend Solid. It has a method that build() uses, and
      #   another class extends it with another size.
      # ---
      When I load a file with
        """
        from cbf import Box, Component, component
        @component
        class Post:
            height = 20
            def foot(self):
                return Box(10, 10, 2)
            def build(self):
                post = Box(4, 4, self.height) + self.foot()
                return post
        @component
        class LongPost(Post):
            height = 40
        with Component("Posts") as model:
            Post().at(x=-50)
            Post(height=30)
            LongPost().at(x=50)
        """
      Then every backend measures 3 solids
      And the total volume is 3*10*10*2 + 4*4*(18 + 28 + 38) mm3

    Scenario Outline: Explain a mistake in an ordinary class
      # ---
      # description: >-
      #   Forgets the decorator, and writes an __init__() that CBF would not call with the sizes.
      # ---
      When I load a file with
        """
        from cbf import Box, component
        class Post:
            height = 20
            def build(self):
                return Box(4, 4, self.height)
        class Own:
            def __init__(self, height):
                self.height = height
            def build(self):
                return Box(4, 4, self.height)
        model = <model>
        """
      Then the file is refused with "<reason>"

      Examples:
        | model             | reason                                 |
        | Post()            | Put @component above class Post.       |
        | component(Own)(5) | Own cannot have a method __init__().   |

    Scenario: Use a class of another file as a component and as a solid
      # ---
      # description: >-
      #   Makes components of a class in another file, and also cuts a hole with the class itself.
      #   So component leaves the class as it is.
      # ---
      Given a model file pins.py with
        """
        from cbf import Cylinder, Solid
        class Pin(Solid):
            d = 8
            def build(self):
                return Cylinder(d=self.d, h=30)
        """
      When I load the model file plate.py with
        """
        import pins
        from cbf import Box, Component, component
        Pin = component(pins.Pin)
        with Component("Plate") as model:
            Box(60, 40, 10) - pins.Pin(d=9)
            Pin()
        """
      Then SolidCraft uses component.create, solid.box, solid.cylinder, component.create, solid.cylinder, component.activate

    Scenario: Extend a class that is a component
      # ---
      # description: >-
      #   Extends a decorated class. The new class has the sizes of the first one, and gives a solid
      #   that can be cut.
      # ---
      When I load a file with
        """
        from cbf import Box, Cylinder, Solid, component
        @component
        class Knob(Solid):
            bore = 10
            def build(self):
                return Cylinder(d=40, h=16) - Cylinder(d=self.bore, h=20)
        class FlatKnob(Knob):
            def build(self):
                return super().build() - Box(Knob.bore, 99, 99)
        model = FlatKnob(bore=12)
        """
      Then it is the same model as Cylinder(d=40, h=16) - Cylinder(d=12, h=20) - Box(10, 99, 99)

    Scenario Outline: Refuse something that is not a class of your own
      # ---
      # description: >-
      #   Uses component on a basic shape, a solid, a function and a class without build(), and makes
      #   mistakes with a class that is right.
      # ---
      When I load a file with
        """
        from cbf import *
        @component
        class Knob(Solid):
            bore = 10
            def build(self):
                return Cylinder(d=40, h=16) - Cylinder(d=self.bore, h=20)
        class Pair(Solid):
            def build(self):
                return Knob()
        class Empty(Solid):
            size = 5
        model = <model>
        """
      Then the file is refused with "<reason>"

      Examples:
        | model                       | reason                                 |
        | component(Box)              | component works on a class of your own |
        | component(Box(9, 9, 9))     | component works on a class of your own |
        | component(lambda: Box(9, 9, 9)) | component works on a class of your own |
        | component(Empty)            | component works on a class of your own |
        | component(Knob, name="")()  | A component needs a name               |
        | Knob(boer=12)               | A Knob has no size 'boer'. Sizes: bore |
        | Knob                        | must be a solid or a component         |
        | Pair()                      | put @component above the class         |
        | Knob() - Box(9, 9, 9)       | in its with block or in build()        |

  @COMPONENT-07
  Rule: The sizes that differ from the class are in the name

    Scenario Outline: The name of a component with other sizes
      # ---
      # description: >-
      #   Gives sizes in another order, a size that is the same as in the class, and whole numbers
      #   with a point. Equal parts must get equal names.
      # ---
      When I load a file with
        """
        from cbf import Anchor, Box, Solid, component
        @component
        class Plate(Solid):
            length = 60
            width = 40
            anchor = Anchor.CENTER
            def build(self):
                return Box(self.length, self.width, 10, anchor=self.anchor)
        model = Plate(<sizes>)
        """
      Then the component is called <name>

      Examples:
        | sizes                | name                       |
        | length=60            | Plate                      |
        | width=40.0           | Plate                      |
        | length=80            | Plate (length=80)          |
        | length=80.0          | Plate (length=80)          |
        | length=80.5          | Plate (length=80.5)        |
        | width=20, length=80  | Plate (length=80, width=20) |
        | anchor=Anchor.BOTTOM | Plate (anchor=BOTTOM)      |

    @cad
    Scenario: Parts with the same and with other sizes
      # ---
      # description: >-
      #   Makes four pins of one class, with two lengths. The STEP file holds every part once, so
      #   there are two shapes in it.
      # ---
      When I load a file with
        """
        from cbf import Box, Component, Solid, component
        @component
        class Pin(Solid):
            height = 20
            def build(self):
                return Box(5, 5, self.height)
        with Component("Row") as model:
            Pin()
            Pin(height=20).at(x=10)
            Pin(height=30).at(x=20)
            Pin(height=30.0).at(x=30)
        """
      Then every backend measures 4 solids
      And the total volume is 2*5*5*20 + 2*5*5*30 mm3
      And every backend saves a STEP file with 2 solids

  @COMPONENT-13
  Rule: A size that follows a parameter is only in the name when it is needed

    Scenario Outline: The name of a component with linked sizes
      # ---
      # description: >-
      #   Links a size to a parameter, which has the same name, another name, or is in a calculation.
      #   A size that is a number stays in the name.
      # ---
      When I load a file with
        """
        from cbf import Box, Parameter, component
        @component(name="Edge coupler")
        class Coupler:
            size = 80
            wall = Parameter(4)
            def build(self):
                return Box(self.size, self.wall, 10)
        size = Parameter(80)
        thick = Parameter(4)
        model = Coupler(<sizes>)
        """
      Then the component is called <name>
      And every design has the components <name>

      Examples:
        | sizes                 | name                  |
        | size=size             | Edge coupler          |
        | size=size, wall=thick | Edge coupler          |
        | size=size / 2 + 5     | Edge coupler          |
        | size=size, wall=6     | Edge coupler (wall=6) |

    @cad
    Scenario: Parts that are linked to different parameters
      # ---
      # description: >-
      #   Makes pins of one class. Two follow the same parameter and one follows another one, so
      #   there are two parts. Only then the names say which parameter it is.
      # ---
      When I load a file with
        """
        from cbf import Box, Component, Parameter, component
        @component
        class Pin:
            height = 20
            def build(self):
                return Box(5, 5, self.height)
        short = Parameter(20)
        long = Parameter(30)
        with Component("Row") as model:
            Pin(height=short)
            Pin(height=short).at(x=10)
            Pin(height=long).at(x=20)
        """
      Then every design has the components Row, Pin (height=short), Pin (height=long)
      And every backend measures 3 solids
      And the total volume is 2*5*5*20 + 5*5*30 mm3
      And every backend saves a design with the parts Pin (height=short), Pin (height=long)

    @cad
    Scenario: One linked part in the program
      # ---
      # description: Reads the name back from a file that the program saved.
      # ---
      When I load a file with
        """
        from cbf import Box, Component, Parameter, component
        @component
        class Pin:
            height = 20
            def build(self):
                return Box(5, 5, self.height)
        height = Parameter(20)
        with Component("Row") as model:
            Pin(height=height)
            Pin(height=height).at(x=10)
        """
      Then every backend measures 2 solids
      And the total volume is 2*5*5*20 mm3
      And every backend saves a design with the parts Pin

    Scenario: A linked size beside the size of the class
      # ---
      # description: >-
      #   Uses the size of the class, and a parameter that is the same now. They are different parts,
      #   because only one of them changes with the parameter.
      # ---
      When I load a file with
        """
        from cbf import Box, Component, Parameter, component
        @component
        class Pin:
            height = 20
            def build(self):
                return Box(5, 5, self.height)
        size = Parameter(20)
        with Component("Row") as model:
            Pin()
            Pin(height=size).at(x=10)
        """
      Then every design has the components Row, Pin, Pin (height=size)
