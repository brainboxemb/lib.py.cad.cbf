Feature: Materials that both programs know

  @COMPONENT-10
  Rule: Materials has the materials that both programs know, with their density

    @cad
    Scenario Outline: The mass of a known material
      # ---
      # description: >-
      #   Makes a block of 1 cm3 of every material in the list. Its mass must be the density of that
      #   material in the program itself.
      # probes: [PROBE-MATERIAL-01, PROBE-MATERIAL-02]
      # ---
      When I load a file with
        """
        from cbf import Box, Component, Materials
        with Component("Block", material=Materials.<name>) as model: Box(10, 10, 10)
        """
      Then every backend measures 1 solid
      And the total mass is <density> g

      Examples:
        | name | density |
        | STEEL | 7.85 |
        | STAINLESS_STEEL | 8.0 |
        | CAST_IRON | 7.2 |
        | ALUMINUM | 2.7 |
        | COPPER | 8.96 |
        | BRASS | 8.5 |
        | TITANIUM | 4.43 |
        | ABS | 1.06 |
        | NYLON | 1.14 |
        | PLA | 1.24 |
        | POLYCARBONATE | 1.2 |
        | GLASS | 2.5 |

    Scenario: The same material in two ways
      # ---
      # description: >-
      #   Uses steel from the list and writes it out. It is the same material, so the program gets it
      #   once.
      # ---
      When I load a file with
        """
        from cbf import Box, Component, Material, Materials
        with Component("Pair") as model:
            with Component("A", material=Materials.STEEL): Box(9, 9, 9)
            with Component("B", material=Material("Steel", density=7.85)): Box(9, 9, 9)
        """
      Then SolidCraft uses component.create, component.create, solid.box, material.create, material.assign, component.create, solid.box, material.assign, component.activate

    Scenario: Refuse a name that is not in the list
      # ---
      # description: >-
      #   Misspells a material. The author must see the line, and not get another material.
      # ---
      When I load a file with
        """
        from cbf import Box, Component, Materials
        with Component("A", material=Materials.STEAL) as model: Box(9, 9, 9)
        """
      Then the file is refused with "line 2"
