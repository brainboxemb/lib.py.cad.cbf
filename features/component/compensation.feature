Feature: Compensation for a printer

  @COMPENSATION-01
  Rule: grow and shrink change a size by the compensation for each side

    Scenario Outline: Correct a size
      # ---
      # description: >-
      #   Corrects a size at two sides and at one, with a fixed and a relative compensation, and with
      #   its limits. Below 0 it works the other way round.
      # ---
      Given the model Box(<size>, 6, 4)
      Then it is the same model as Box(<result>, 6, 4)

      Examples:
        | size                                                               | result |
        | shrink(10, Compensation(0.1))                                      | 9.8    |
        | grow(10, Compensation(0.1))                                        | 10.2   |
        | grow(10, Compensation(0.1), sides=1)                               | 10.1   |
        | grow(10, Compensation(0.5, relative=0.05))                         | 12     |
        | grow(10, Compensation(relative=0.005, minimum=0.15))               | 10.3   |
        | grow(40, Compensation(relative=0.005, minimum=0.15))               | 40.4   |
        | grow(40, Compensation(relative=0.05, maximum=0.5))                 | 41     |
        | grow(10, Compensation(-0.25))                                      | 9.5    |
        | shrink(10, Compensation())                                         | 10     |

  @COMPENSATION-02
  Rule: A corrected size follows a parameter

    @cad
    Scenario: Change the size and the compensation in the program, to and fro
      # ---
      # description: >-
      #   Makes the size larger, so that the relative part becomes more than the minimum, and back
      #   again. Then changes what the printer needs.
      # ---
      When I load a file with
        """
        from cbf import Box, Compensation, Parameter, grow, shrink
        size = Parameter(10)
        printer = Parameter(0.1)
        length = grow(size, Compensation(relative=0.005, minimum=0.15))
        model = Box(length, shrink(20, Compensation(printer)), 4)
        """
      Then in every program there is 1 solid
      And its volume is 10.3*19.8*4 mm3
      Then with size = 40 mm in every program there is 1 solid
      And its volume is 40.4*19.8*4 mm3
      Then with size = 10 mm in every program there is 1 solid
      And its volume is 10.3*19.8*4 mm3
      Then with printer = 0.3 mm in every program there is 1 solid
      And its volume is 10.3*19.4*4 mm3

  @COMPENSATION-03
  Rule: A component of your own class has a compensation, which only its build() uses

    Scenario Outline: Give a component a compensation
      # ---
      # description: >-
      #   Gives it above the class and with component(), and leaves it out. Another color or another
      #   compensation keeps the rest as it was.
      # ---
      When I load a file with
        """
        from cbf import Box, Compensation, component, shrink
        PRINT = Compensation(0.1)
        @component<given>
        class Pin:
            size = 10
            def build(self):
                return Box(shrink(self.size, self.compensation), 6, 4)
        model = <model>
        """
      Then the component is called <name>
      And the component holds Box(<result>, 6, 4)

      Examples:
        | given                 | model                                                | name          | result |
        |                       | Pin()                                                | Pin           | 10     |
        | (compensation=PRINT)  | Pin()                                                | Pin           | 9.8    |
        | (compensation=PRINT)  | Pin(size=20)                                         | Pin (size=20) | 19.8   |
        |                       | component(Pin, compensation=PRINT)()                 | Pin           | 9.8    |
        | (compensation=PRINT)  | component(Pin, name="Peg")()                         | Peg           | 9.8    |
        | (compensation=PRINT)  | component(Pin, compensation=Compensation(0.5))()     | Pin           | 9      |

    Scenario: A solid in it does not take over the compensation
      # ---
      # description: >-
      #   Uses a shape of an own class in the build() of a component with a compensation.
      # ---
      When I load a file with
        """
        from cbf import Box, Compensation, Solid, component, shrink
        class Rod(Solid):
            def build(self):
                return Box(shrink(10, self.compensation), 6, 4)
        @component(compensation=Compensation(0.1))
        class Holder:
            def build(self):
                return Rod()
        model = Holder()
        """
      Then the component is called Holder
      And the component holds Box(10, 6, 4)

    Scenario: A class with a size of that name keeps it
      # ---
      # description: >-
      #   Loads a class that already had a size with the name compensation.
      # ---
      When I load a file with
        """
        from cbf import Box, component
        @component
        class Pin:
            compensation = 3
            def build(self):
                return Box(self.compensation, 6, 4)
        model = Pin(compensation=5)
        """
      Then the component is called Pin (compensation=5)
      And the component holds Box(5, 6, 4)

    Scenario: Refuse one name for two compensations
      # ---
      # description: >-
      #   Uses a part with and without a compensation in one design. They have another shape.
      # ---
      When I load a file with
        """
        from cbf import Box, Compensation, Component, component, shrink
        @component
        class Pin:
            def build(self):
                return Box(shrink(10, self.compensation), 6, 4)
        Printed = component(Pin, compensation=Compensation(0.1))
        with Component("Pair") as model:
            Pin()
            Printed().at(y=20)
        """
      Then it cannot be translated because "Pin"

  @COMPENSATION-04
  Rule: A compensation that cannot be right is refused

    Scenario Outline: Refuse a compensation
      # ---
      # description: >-
      #   Tries limits that do not go together, a wrong number of sides, something that is no
      #   compensation, and a size of which nothing is left.
      # ---
      When I write Box(<size>, 6, 4)
      Then it is refused because "<message>"

      Examples:
        | size                                                   | message                                      |
        | grow(10, Compensation(minimum=0.3, maximum=0.1))       | minimum must not be above maximum            |
        | grow(10, Compensation("a"))                            | fixed must be a number                       |
        | grow(10, Compensation(relative="a"))                   | relative must be a number                    |
        | grow(10, Compensation(0.1), sides=3)                   | sides must be 1 or 2, got 3                  |
        | grow(10, 0.1)                                          | as in Compensation(0.1), got 0.1             |
        | grow(10, None)                                         | grow needs a Compensation                    |
        | shrink(0.15, Compensation(0.1))                        | shrink leaves nothing of a size of 0.15      |
        | component(Box, compensation=0.1)                       | compensation must be a Compensation          |

    Scenario: Refuse a compensation for a class that has something else with that name
      # ---
      # description: Gives a compensation to a class with a size called compensation.
      # ---
      When I load a file with
        """
        from cbf import Box, Compensation, component
        @component(compensation=Compensation(0.1))
        class Pin:
            compensation = 3
            def build(self):
                return Box(self.compensation, 6, 4)
        model = Pin()
        """
      Then the file is refused with "Pin already has something else with the name compensation"
