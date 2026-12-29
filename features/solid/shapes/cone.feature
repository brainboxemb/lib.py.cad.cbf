Feature: Cone

  @CONE-01
  Rule: A cone has the middle of its height at the origin and points up along its axis, by default Z

    Scenario: A turned cone is created in its final position
      # ---
      # description: Checks that a cone along X needs no separate rotation afterwards.
      # ---
      Given the model Cone(d=40, top_d=20, h=30, axis=Axis.X)
      Then SolidCraft receives
        """
        solid.cone: {diameter: 40, top_diameter: 20, height: 30, base: [-15, 0, 0], axis: [1, 0, 0], operation: new, body_name: Body1}
        """
      And MitCAD uses cone

    @cad
    Scenario Outline: Measure a cone
      # ---
      # description: >-
      #   Measures a cone with a point, a narrower top and a wider top. The widest end decides how
      #   large the bounding box is.
      # ---
      Given the model Cone(d=40, top_d=<top>, h=30)
      Then every backend measures 1 solid
      And it lies between [<low>, <low>, -15] and [<high>, <high>, 15]
      And its volume is <volume> mm3

      Examples:
        | top | low | high | volume                           |
        | 0   | -20 | 20   | pi*30/3*20**2                    |
        | 20  | -20 | 20   | pi*30/3*(20**2 + 20*10 + 10**2)  |
        | 60  | -30 | 30   | pi*30/3*(20**2 + 20*30 + 30**2)  |

    @cad
    Scenario Outline: The bottom is at the low side of the axis
      # ---
      # description: >-
      #   Checks which way a cone points. Its bounding box is the same both ways, so we cut off
      #   the high half and look at what is left.
      # notes: >-
      #   Cutting off the high half leaves the wide part, from radius 20 to radius 15.
      # ---
      Given the model Cone(d=40, top_d=20, h=30, axis=<axis>) - Box(50, 50, 50, anchor=<low side>)
      Then every backend measures 1 solid
      And it lies between <minimum> and <maximum>
      And its volume is pi*15/3*(20**2 + 20*15 + 15**2) mm3

      Examples:
        | axis   | low side      | minimum         | maximum     |
        | Axis.X | Anchor.LEFT   | [-15, -20, -20] | [0, 20, 20] |
        | Axis.Y | Anchor.FRONT  | [-20, -15, -20] | [20, 0, 20] |
        | Axis.Z | Anchor.BOTTOM | [-20, -20, -15] | [20, 20, 0] |

  @CONE-02
  Rule: A cone takes a diameter or a radius for each end, and has a point without a top

    Scenario Outline: Different ways to write the same cone
      # ---
      # description: >-
      #   Checks that a radius and a diameter can be mixed, and that a cone without a top has a
      #   point.
      # ---
      Given the model <model>
      Then it is the same model as <same>

      Examples:
        | model                       | same                        |
        | Cone(r=20, h=30)            | Cone(d=40, top_d=0, h=30)   |
        | Cone(d=40, top_r=10, h=30)  | Cone(d=40, top_d=20, h=30)  |

    Scenario Outline: Refuse wrong sizes
      # ---
      # description: >-
      #   Checks that a missing size, a size that is given twice and a negative top are refused,
      #   each with its own message.
      # ---
      When I write <model>
      Then it is refused because "<message>"

      Examples:
        | model                               | message                                     |
        | Cone(h=30)                          | Give a cone either d or r, not both         |
        | Cone(d=40, top_d=20, top_r=10, h=30) | Give a cone either top_d or top_r, not both |
        | Cone(d=40, top_d=-1, h=30)          | top diameter must not be negative           |

    Scenario Outline: Refuse a cone that is as wide at both ends
      # ---
      # description: >-
      #   Checks that such a cone is refused for every program, also when a calculation makes the ends
      #   differ by a rounding. A small difference that the author means is fine.
      # notes: >-
      #   0.1 + 0.2 is 0.30000000000000004 for a computer.
      # probes: [PROBE-CONE-01]
      # ---
      When I write <model>
      Then it is refused because "so it is a cylinder. Use Cylinder."

      Examples:
        | model                                |
        | Cone(d=40, top_d=40, h=30)           |
        | Cone(d=40, top_r=20, h=30)           |
        | Cone(d=0.3, top_d=0.1 + 0.2, h=30)   |

    @cad
    Scenario: Allow ends that are nearly as wide
      # ---
      # description: Checks that a cone that narrows by only 0.001 is still a cone in both programs.
      # ---
      Given the model Cone(d=40, top_d=39.999, h=30)
      Then every backend measures 1 solid
      And its volume is pi*30/12*(40**2 + 40*39.999 + 39.999**2) mm3
