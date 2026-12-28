Feature: Build a model

  @BUILD-01
  Rule: Building a model gives the size that we calculated by hand

    The three bores of the cube overlap in the middle. Together they remove
    3*pi*r**2*size - 8*sqrt(2)*r**3.

    The sphere of csg_cube has radius R = 100/3 and sticks out of the six faces of
    the cube. Each cap has height h = R - 25 = 25/3 and volume pi*h**2*(3*R - h)/3.
    The bores end inside the sphere.

    @cad
    Scenario Outline: Measure an example
      Given a file loaded from examples/<file>
      Then every backend measures 1 solid
      And it lies between <minimum> and <maximum>
      And its volume is <volume> mm3

      Examples:
        | file                                | minimum         | maximum      | volume |
        | solid/operations/plate.py           | [-30, -20, -5]  | [30, 20, 5]  | 60*40*10 - 2*pi*4**2*10 |
        | solid/placement/tilted_hole.py      | [-30, -20, -5]  | [30, 20, 5]  | 60*40*10 - pi*4**2*10/(3**0.5/2) |
        | solid/operations/cube_with_bores.py | [-25, -25, -25] | [25, 25, 25] | 50**3 - (3*pi*10**2*50 - 8*2**0.5*10**3) |
        | complete/csg_cube.py                | [-25, -25, -25] | [25, 25, 25] | 4/3*pi*(100/3)**3 - 2*pi*(25/3)**2*(100 - 25/3) - (3*pi*(50/3)**2*50 - 8*2**0.5*(50/3)**3) |
        | solid/shapes/all_shapes.py          | [-70, -14, 0]   | [79, 14, 20] | 20**3 + pi*10**2*20 + pi*20/3*(10**2 + 10*5 + 5**2) + 4/3*pi*10**3 + 2*pi**2*10*4**2 |
