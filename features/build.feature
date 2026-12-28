Feature: Build a model

  @BUILD-01
  Rule: Building a model gives the size that we calculated by hand

    The three bores of the cube overlap in the middle. Together they remove
    3*pi*r**2*size - 8*sqrt(2)*r**3.

    @cad
    Scenario Outline: Measure an example
      Given a file loaded from examples/<file>
      Then every backend measures 1 solid
      And it lies between <minimum> and <maximum>
      And its volume is <volume> mm3

      Examples:
        | file               | minimum         | maximum      | volume |
        | plate.py           | [-30, -20, -5]  | [30, 20, 5]  | 60*40*10 - 2*pi*4**2*10 |
        | tilted_hole.py     | [-30, -20, -5]  | [30, 20, 5]  | 60*40*10 - pi*4**2*10/(3**0.5/2) |
        | cube_with_bores.py | [-25, -25, -25] | [25, 25, 25] | 50**3 - (3*pi*10**2*50 - 8*2**0.5*10**3) |

  @BUILD-02
  Rule: A CAD program can give a picture of the design

    @cad
    Scenario: Take a picture
      Given a file loaded from examples/plate.py
      Then every backend gives a PNG picture
