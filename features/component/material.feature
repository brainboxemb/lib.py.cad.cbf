Feature: Material of a component

  @COMPONENT-09
  Rule: The CAD program knows the mass of a component with a material

    @cad
    Scenario: The mass of parts with and without a material
      # ---
      # description: >-
      #   Makes two blocks of PETG in one component, places it twice, and puts a block without a
      #   material in it. Only the solids with a material have a mass.
      # probes: [PROBE-MATERIAL-01, PROBE-MATERIAL-02]
      # ---
      When I load a file with
        """
        from cbf import Box, Component, Material
        petg = Material("PETG", density=1.27)
        with Component("Row") as model:
            with Component("Part", material=petg) as part:
                Box(10, 10, 10)
                Box(10, 10, 20).at(x=20)
                with Component("Rest"): Box(10, 10, 10).at(x=40)
            part.copy().at(y=50)
        """
      Then every backend measures 6 solids
      And 4 of them have a mass
      And the total mass is 2*3*1.27 g

    @cad
    Scenario Outline: A material that the program has already
      # ---
      # description: >-
      #   Uses names that both programs, or one of them, give to a material of their own. With
      #   another density, CBF must use the density of the model.
      # probes: [PROBE-MATERIAL-01, PROBE-MATERIAL-02]
      # ---
      When I load a file with
        """
        from cbf import Box, Component, Material
        with Component("Two") as model:
            for name in ("A", "B"):
                metal = Material("<name>", density=<density>)
                with Component(name, material=metal): Box(10, 10, 10)
        """
      Then every backend measures 2 solids
      And the total mass is 2*<density> g

      Examples:
        | name  | density |
        | Steel | 7.85    |
        | steel | 7.85    |
        | Steel | 7.9     |
        | Oak   | 0.6     |
        | POM   | 1.5     |

    Scenario Outline: Refuse a material
      # ---
      # description: >-
      #   Checks a wrong name, a wrong density, and a text where a material belongs.
      # ---
      When I load a file with
        """
        from cbf import Box, Component, Material
        with Component("A", material=<material>) as model: Box(9, 9, 9)
        """
      Then the file is refused with "<reason>"

      Examples:
        | material                       | reason                          |
        | "PETG"                         | material must be a Material     |
        | "Steel"                        | as in Materials.STEEL           |
        | Material("", density=1)        | A material needs a name         |
        | Material("x" * 129, density=1) | one line of at most 128         |
        | Material("a" + chr(10) + "b", density=1) | one line of at most 128         |
        | Material("PETG", density=0)    | density must be greater than 0  |
        | Material("PETG", density=1270) | at most 1000 g/cm³              |

    Scenario: Refuse one name for two materials
      # ---
      # description: >-
      #   Uses the same name with another density, in capitals and not. A CAD program cannot have
      #   both.
      # ---
      When I load a file with
        """
        from cbf import Box, Component, Material
        with Component("Pair") as model:
            with Component("A", material=Material("PETG", density=1.27)): Box(9, 9, 9)
            with Component("B", material=Material("petg", density=1.3)): Box(9, 9, 9)
        """
      Then it cannot be translated because "The material petg (1.3 g/cm³), without a color differs from PETG (1.27 g/cm³), without a color of"

  @COMPONENT-11
  Rule: A material can have a color, and the color of a component goes before it

    @cad
    Scenario: The color of the material and of the component
      # ---
      # description: >-
      #   Makes two blocks of green steel, of which one is a blue component. The programs have a Steel
      #   of their own with this density, which must not hide the green.
      # probes: [PROBE-MATERIAL-01, PROBE-MATERIAL-02]
      # ---
      When I load a file with
        """
        from cbf import Box, Component, Material
        steel = Material("Steel", density=7.85, color="#00FF00")
        with Component("Pair") as model:
            with Component("Plain", material=steel): Box(20, 20, 20)
            with Component("Blue", material=steel, color="#0000ff"): Box(20, 20, 20).at(x=30)
        """
      Then every picture shows the colors green, blue

    @cad
    Scenario: The mass of a material with a color
      # ---
      # description: >-
      #   Measures two blocks of 1 cm3, with and without a color of their own. The color must not
      #   change what they weigh.
      # ---
      When I load a file with
        """
        from cbf import Box, Component, Material
        steel = Material("Steel", density=7.85, color="#00ff00")
        with Component("Pair") as model:
            with Component("Plain", material=steel): Box(10, 10, 10)
            with Component("Blue", material=steel, color="#0000ff"): Box(10, 10, 10).at(x=30)
        """
      Then every backend measures 2 solids
      And the total mass is 2*7.85 g

    Scenario: Refuse one name for two colors
      # ---
      # description: >-
      #   Uses the same name and density with two colors. A material has one color in a CAD program,
      #   and the message must show what the difference is.
      # ---
      When I load a file with
        """
        from cbf import Box, Component, Material
        orange = Material("PETG", density=1.27, color="#ff8800")
        petg = Material("PETG", density=1.27)
        with Component("Pair") as model:
            with Component("A", material=orange): Box(9, 9, 9)
            with Component("B", material=petg): Box(9, 9, 9)
        """
      Then it cannot be translated because "PETG (1.27 g/cm³), without a color differs from PETG (1.27 g/cm³), #ff8800 of"

    Scenario: Refuse a color that is wrong
      # ---
      # description: >-
      #   Checks that the color of a material is written as that of a component.
      # ---
      When I write Material("PETG", density=1.27, color="orange")
      Then it is refused because "color must be like '#ff8800', got 'orange'"
