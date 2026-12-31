Feature: Configurations of a model

  @CONFIGURATION-01
  Rule: A design has a list of configurations, and shows the active one

    @cad
    Scenario Outline: Choose a size in the program
      # ---
      # description: >-
      #   Builds one plate with three sizes, and chooses each of them in the CAD program itself.
      #   Medium gives no value, so it has the sizes of the file. The width is a calculation, but
      #   Large gives it a number of its own.
      # probes: [PROBE-CONFIGURATION-01, PROBE-CONFIGURATION-02]
      # ---
      When I load a file with
        """
        from cbf import Box, Configuration, Configurations, Parameter
        size = Parameter(80)
        width = Parameter(size / 2)
        model = Configurations(
            Box(size, width, 10),
            Configuration("Small", size=60),
            Configuration("Medium"),
            Configuration("Large", size=100, width=70),
            active="Medium",
        )
        """
      Then with configuration <name> every program has 1 solid
      And its volume is <volume> mm3

      Examples:
        | name   | volume    |
        | Small  | 60*30*10  |
        | Medium | 80*40*10  |
        | Large  | 100*70*10 |

    @cad
    Scenario Outline: A new design shows the active configuration
      # ---
      # description: Checks the design as CBF leaves it. Without active, that is the first one.
      # ---
      When I load a file with
        """
        from cbf import Box, Configuration, Configurations, Parameter
        size = Parameter(80)
        model = Configurations(
            Box(size, 20, 10), Configuration("Small", size=60), Configuration("Large", size=100)<active>
        )
        """
      Then every backend measures 1 solid
      And its volume is <volume> mm3

      Examples:
        | active           | volume    |
        |                  | 60*20*10  |
        | , active="Large" | 100*20*10 |

    @cad
    Scenario: A number of holes in every configuration
      # ---
      # description: >-
      #   Checks a count and a component. Short begins with one hole, and Long still has its holes in
      #   the same direction.
      # ---
      When I load a file with
        """
        from cbf import *
        holes = Parameter(1, Type.COUNT)
        bar = Box(100, 20, 5)
        with Component("Bar") as model:
            with Sketch(bar.top) as drill:
                Circle(d=6).at(x=-40).pattern(Linear(holes, x=20))
            bar - drill.extrude(-5)
        model = Configurations(model, Configuration("Short"), Configuration("Long", holes=5))
        """
      Then with configuration Long every program has 1 solid
      And its volume is 100*20*5 - 5*pi*9*5 mm3

  @CONFIGURATION-02
  Rule: A mistake in a configuration is explained

    Scenario Outline: Refuse a wrong table
      # ---
      # description: Checks the mistakes that an author can make in the names and in the values.
      # ---
      When I load a file with
        """
        from cbf import *
        size = Parameter(80)
        holes = Parameter(2, Type.COUNT)
        model = Configurations(Box(size, 10, 10), <rows>)
        """
      Then the file is refused with "<message>"

      Examples:
        | rows                                                       | message |
        | Configuration("A", length=3)                               | model.py, line 4: Configuration 'A' gives length a value, and there is no parameter with that name. |
        | Configuration("A", size="big")                             | Configuration 'A', size: It must be a number, got 'big'. |
        | Configuration("A", holes=2.5)                              | Configuration 'A', holes: A count must be a whole number, got 2.5. |
        | Configuration("A", size=2 * size)                          | Configuration 'A' needs a number for size, and not a calculation |
        | Configuration("A", size=1), Configuration("A", size=2)     | Two configurations have the name 'A'. |
        | Configuration("", size=1)                                  | A configuration needs a name |
        | Configuration("A" * 129, size=1)                           | The name of a configuration has at most 128 characters |
        | Configuration("A")                                         | Configurations needs a configuration that gives a parameter a value |
        | "Small"                                                    | needs one or more of Configuration('Small', size=60), got 'Small'. |
        | Configuration("A", size=1), active="B"                     | active must be the name of a configuration, got 'B'. There are 'A'. |
        | Configuration("A", size=0)                                 | In configuration 'A': model.py, line 4: length must be greater than 0 |

    Scenario: Refuse a value that nothing follows
      # ---
      # description: >-
      #   Checks a parameter that no size uses. The configuration would look different in the list, and
      #   be the same.
      # ---
      When I load a file with
        """
        from cbf import *
        size = Parameter(80)
        wall = Parameter(4)
        model = Configurations(Box(size, 10, 10), Configuration("A", size=60, wall=5))
        """
      Then the file cannot be translated because "model.py:4: Configuration 'A' gives wall a value, and nothing in the model follows wall."

    Scenario: Refuse configurations that are not the model
      # ---
      # description: Checks that a table under another name is not left out without a message.
      # ---
      When I load a file with
        """
        from cbf import *
        size = Parameter(80)
        model = Box(size, 10, 10)
        sizes = Configurations(model, Configuration("A", size=60))
        """
      Then the file is refused with "sizes has configurations that nothing uses."

  @CONFIGURATION-03
  Rule: Every configuration has the same steps, with other values

    Scenario Outline: Refuse another shape in a configuration
      # ---
      # description: >-
      #   Checks a model that is not the same for every size, because it uses the number of the moment.
      #   The program would keep the steps of the active configuration.
      # ---
      When I load a file with
        """
        from cbf import *
        size = Parameter(80)
        now = cadmath.value(size)
        model = Configurations(<model>, Configuration("Small", size=60), Configuration("Large", size=100))
        """
      Then the file cannot be translated because "In configuration 'Large' this is another shape than in 'Small', and not only another size."

      Examples:
        | model |
        | Box(size, now / 2, 10) |
        | Box(size, 20, 10) if now < 80 else Cylinder(d=size, h=10) |
        | Box(size, 20, 10) if now < 80 else Box(size, 20, 10) - Box(5, 5, 20) |

    @cad
    Scenario Outline: A place that a parameter falls out of
      # ---
      # description: >-
      #   Checks a box of which the front stays in its place. CBF calculates that place with half the
      #   depth, and a computer rounds that differently for every depth. It is no other shape.
      # ---
      When I load a file with
        """
        from cbf import *
        guide = Parameter(6)
        room = Box(10, guide + 1 - 2.3, 5, anchor=Anchor.FRONT_BOTTOM).at(y=2.3)<turn>
        model = Configurations(
            room, Configuration("Small", guide=4), Configuration("Medium"), active="Medium"
        )
        """
      Then with configuration <name> every program has 1 solid
      And its volume is <volume> mm3

      Examples:
        | turn          | name   | volume   |
        |               | Medium | 10*4.7*5 |
        |               | Small  | 10*2.7*5 |
        | .rotate(z=30) | Medium | 10*4.7*5 |
        | .rotate(z=30) | Small  | 10*2.7*5 |

  @CONFIGURATION-04
  Rule: A file that another one imports gives only its model

    Scenario: Use a model with configurations in another model
      # ---
      # description: >-
      #   Checks that the sizes of a knob do not fill the design that it is used in. There it has the
      #   sizes of its own file.
      # ---
      Given a model file knob.py with
        """
        from cbf import Configuration, Configurations, Cylinder, Parameter
        size = Parameter(40)
        knob = Configurations(Cylinder(d=size, h=16), Configuration("Small", size=20))
        """
      When I load the model file plate.py with
        """
        from cbf import Box
        from knob import knob
        model = Box(100, 100, 5) + knob
        """
      Then it is the same model as Box(100, 100, 5) + Cylinder(d=40, h=16)
