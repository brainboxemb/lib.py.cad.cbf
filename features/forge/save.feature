Feature: Save a design

  @SAVE-01
  Rule: A saved file holds the whole design

    @cad
    Scenario: The design file can be opened again and has the same volume
      # ---
      # description: >-
      #   Saves the design, opens that file again in the program and measures it. An empty or
      #   incomplete file is noticed that way.
      # ---
      Given a file loaded from examples/solid/operations/plate.py
      Then every backend saves a design of 60*40*10 - 2*pi*4**2*10 mm3

    @cad
    Scenario Outline: A STEP file has every solid
      # ---
      # description: >-
      #   Checks that a model that fell apart has all its solids in the STEP file, and not only
      #   the first.
      # ---
      Given the model <model>
      Then every backend saves a STEP file with <count> solids

      Examples:
        | model                                          | count |
        | Box(60, 40, 10) - Cylinder(d=8, h=20)          | 1     |
        | Box(60, 10, 10) - Box(20, 20, 20)              | 2     |

  @SAVE-02
  Rule: Another kind of file is refused

    Scenario: Refuse a drawing
      # ---
      # description: >-
      #   Checks that a kind of file that a program cannot save gives an error that names the
      #   kinds that it can.
      # ---
      Then SolidCraft refuses to save plate.dxf because it saves .sc or .step
      And MitCAD refuses to save plate.dxf because it saves .mitcad or .step
