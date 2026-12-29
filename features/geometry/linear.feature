Feature: The Linear layout of a pattern

  @LINEAR-01
  Rule: Linear puts the copies in a row, each one step further

    @cad
    Scenario Outline: Measure where a row begins and ends
      # ---
      # description: >-
      #   Repeats a cube of 2 mm in different directions. The count includes the cube itself, and
      #   without centered the first copy is where the cube was.
      # ---
      Given the model Box(2, 2, 2).pattern(<layout>)
      Then every backend measures 1 solid
      And it lies between <minimum> and <maximum>
      And its volume is <count>*8 mm3

      Examples:
        | layout                            | minimum       | maximum     | count |
        | Linear(4, x=20)                   | [-1, -1, -1]  | [61, 1, 1]  | 4     |
        | Linear(4, x=-20)                  | [-61, -1, -1] | [1, 1, 1]   | 4     |
        | Linear(3, z=5)                    | [-1, -1, -1]  | [1, 1, 11]  | 3     |
        | Linear(3, x=3, y=4)               | [-1, -1, -1]  | [7, 9, 1]   | 3     |
        | Linear(4, x=20, centered=True)    | [-31, -1, -1] | [31, 1, 1]  | 4     |

  @LINEAR-03
  Rule: within gives as many copies as fit

    Scenario Outline: Count what fits
      # ---
      # description: >-
      #   Checks a length with room to spare, one that fits exactly, one just too short, and one
      #   that a computer cannot write down exactly. A slanted row is measured along the row.
      # ---
      Given the model Box(1, 1, 1).pattern(Linear(<step>, within=<length>))
      Then it is the same model as Box(1, 1, 1).pattern(Linear(<count>, <step>))

      Examples:
        | step     | length | count |
        | y=50     | 230    | 5     |
        | y=50     | 200    | 5     |
        | y=50     | 199.9  | 4     |
        | y=-50    | 100    | 3     |
        | x=0.1    | 0.3    | 4     |
        | x=3, y=4 | 10     | 3     |
        | y=50     | 0      | 1     |

  @LINEAR-02
  Rule: A Linear that is not possible is refused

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
        | Linear(0, x=20)                     | count must be a whole number of 1 or more |
        | Linear(2.5, x=20)                   | count must be a whole number of 1 or more |
        | Linear(x=20)                        | either a count or within                 |
        | Linear(4, x=20, within=99)          | either a count or within                 |
        | Linear(x=20, within=-1)             | Nothing fits within -1                   |
        | Linear(4)                           | needs a step along x, y or z             |
        | Linear(4, x="20")                   | step x must be a number                  |
