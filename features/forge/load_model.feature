Feature: Load a model file

  @LOAD-01
  Rule: A model file only describes the shape; forge loads and builds it

    Scenario: Load without a backend
      Given a file loaded from examples/solid/operations/plate.py
      Then it is the same model as Box(60, 40, 10) - Cylinder(d=8, h=20) - Cylinder(d=8, h=20).move(x=15)

    @cad
    Scenario: The same file is built by every backend
      Given a file loaded from examples/solid/operations/plate.py
      Then every backend measures 1 solid
      And it lies between [-30, -20, -5] and [30, 20, 5]
      And its volume is 60*40*10 - 2*pi*4**2*10 mm3

  @LOAD-02
  Rule: A wrong model file is refused with the place of the mistake

    Scenario Outline: Refuse a wrong file
      When I load a file with
        """
        from cbf import Box
        <line>
        """
      Then the file is refused with "<message>"

      Examples:
        | line                 | message                                        |
        | model = Box(1, 0, 1) | model.py, line 2: width must be greater than 0 |
        | model = (            | model.py, line 2: '(' was never closed         |
        | size = 5             | model.py: name the final shape `model`         |
        | model = 5            | model.py: `model` must be a solid, not int     |
