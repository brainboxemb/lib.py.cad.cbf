Feature: The Rectangular layout of a pattern

  @RECTANGULAR-01
  Rule: Rectangular puts the copies in rows and columns

    @cad
    Scenario Outline: Measure a grid in two directions
      # ---
      # description: >-
      #   Checks that the first count belongs to the first direction that has a step, in the order
      #   x, y, z. A grid can also stand upright.
      # ---
      Given the model Box(2, 2, 2).pattern(<layout>)
      Then every backend measures 1 solid
      And it lies between <minimum> and <maximum>
      And its volume is 6*8 mm3

      Examples:
        | layout                                    | minimum         | maximum     |
        | Rectangular(3, 2, x=30, y=40)             | [-1, -1, -1]    | [61, 41, 1] |
        | Rectangular(3, 2, x=30, z=20)             | [-1, -1, -1]    | [61, 1, 21] |
        | Rectangular(3, 2, x=30, y=40, centered=True) | [-31, -21, -1] | [31, 21, 1] |

    @cad
    Scenario: Leave one direction of a grid with a single copy
      # ---
      # description: >-
      #   Checks a grid whose count was calculated as 1 in one direction, because the programs have
      #   no pattern of one.
      # ---
      Given the model Box(2, 2, 2).pattern(Rectangular(1, 3, x=30, y=40))
      Then every backend measures 1 solid
      And it lies between [-1, -1, -1] and [1, 81, 1]

  @RECTANGULAR-02
  Rule: A Rectangular that is not possible is refused

    Scenario Outline: Refuse a wrong layout
      # ---
      # description: >-
      #   Checks that every mistake is refused when the author writes it, with a message that says
      #   what is wrong.
      # ---
      When I write Box(2, 2, 2).pattern(<layout>)
      Then it is refused because "<message>"

      Examples:
        | layout                              | message                                  |
        | Rectangular(3, 2, x=30)             | needs a step along two of x, y and z     |
        | Rectangular(3, 2, x=3, y=3, z=3)    | needs a step along two of x, y and z     |
        | Rectangular(3, 0, x=3, y=3)         | count must be a whole number of 1 or more |
