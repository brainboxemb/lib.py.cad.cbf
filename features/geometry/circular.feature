Feature: The Circular layout of a pattern

  @CIRCULAR-01
  Rule: Circular puts the copies around an axis, and turns them along

    @cad
    Scenario Outline: Measure copies around an axis
      # ---
      # description: >-
      #   Repeats a bar that is long in the direction of the axis that it goes around. So its
      #   bounding box shows both the place of every copy and that it turned along.
      # ---
      Given the model <bar>.pattern(<layout>)
      Then every backend measures 1 solid
      And it lies between <minimum> and <maximum>
      And its volume is <count>*48 mm3

      Examples:
        | bar                      | layout                                      | minimum        | maximum      | count |
        | Box(6, 2, 4).move(x=20)  | Circular(4)                                 | [-23, -23, -2] | [23, 23, 2]  | 4     |
        | Box(6, 2, 4).move(x=20)  | Circular(2, angle=90)                       | [-1, -1, -2]   | [23, 23, 2]  | 2     |
        | Box(6, 2, 4).move(x=20)  | Circular(2, angle=-90)                      | [-1, -23, -2]  | [23, 1, 2]   | 2     |
        | Box(6, 2, 4).move(x=20)  | Circular(3, angle=180)                      | [-23, -1, -2]  | [23, 23, 2]  | 3     |
        | Box(4, 6, 2).move(y=20)  | Circular(2, angle=90, axis=Axis.X)          | [-2, -1, -1]   | [2, 23, 23]  | 2     |
        | Box(2, 4, 6).move(z=20)  | Circular(2, angle=90, axis=Axis.Y)          | [-1, -2, -1]   | [23, 2, 23]  | 2     |
        | Box(6, 2, 4).move(x=20)  | Circular(2, angle=180, center=(10, 0))      | [-3, -1, -2]   | [23, 1, 2]   | 2     |

  @CIRCULAR-02
  Rule: A Circular that is not possible is refused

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
        | Circular(0)                         | count must be a whole number of 1 or more |
        | Circular(4, angle=0)                | at most a full turn of 360, and not 0    |
        | Circular(4, angle=400)              | at most a full turn of 360, and not 0    |
        | Circular(4, axis="z")               | axis must be an Axis                     |
        | Circular(4, center=(5,))            | center must be a point                   |
