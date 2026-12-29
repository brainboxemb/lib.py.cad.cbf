Feature: Combine shapes on a sketch

  @SKETCH-02
  Rule: Shapes may cross, touch or lie inside each other
    # ---
    # notes: >-
    #   CBF does not look where the outlines are. The CAD program joins the shapes in a
    #   sketch, and cuts a hole from the solid.
    # ---

    Scenario: All holes are one cut
      # ---
      # description: >-
      #   Checks that two holes come together in one sketch and one cut, and not in one for each
      #   hole.
      # ---
      Given the sketch on Plane.XY
        """
        Rectangle(60, 40) - Circle(d=8) - Circle(d=8).at(x=15)
        """
      When I write sketch.extrude(5)
      Then MitCAD uses sketch, extrude, sketch, extrude, combine

    @cad
    Scenario Outline: Measure a drawing
      # ---
      # description: >-
      #   Combines shapes that lie inside each other, cross the outline or only touch it. The area
      #   shows whether the result is right in every case.
      # ---
      Given the sketch on Plane.XY
        """
        <drawing>
        """
      And the model sketch.extrude(5)
      Then every backend measures 1 solid
      And its volume is 5*(<area>) mm3

      Examples: Cut
        | drawing                                           | area                |
        | Rectangle(60, 40) - Circle(d=20)                  | 2400 - pi*100       |
        | Rectangle(60, 40) - Circle(d=20).at(x=30)       | 2400 - pi*50        |
        | Rectangle(60, 40) - Circle(d=20).at(x=20)       | 2400 - pi*100       |
        | Rectangle(10, 10) - Rectangle(4, 4).at(x=3)     | 84                  |
        | Rectangle(60, 40) - Circle(d=20) + Circle(d=8)    | 2400 - pi*(100-16)  |

      Examples: Join and intersect
        | drawing                                           | area                |
        | Rectangle(60, 40) + Circle(d=20).at(x=30)       | 2400 + pi*50        |
        | Rectangle(60, 40) + Circle(d=20)                  | 2400                |
        | Rectangle(10, 10) + Rectangle(10, 10).at(x=10)  | 200                 |
        | Circle(d=8).at(x=-15) + Circle(d=8).at(x=15)  | 2*pi*16             |
        | Rectangle(10, 10) & Rectangle(10, 10).at(x=5)   | 50                  |

    @cad
    Scenario: Warn when a drawing falls apart
      # ---
      # description: >-
      #   Checks that a sketch that is cut in two gives the same warning as a solid that is cut in
      #   two.
      # ---
      Given the sketch on Plane.XY
        """
        Rectangle(60, 10) - Rectangle(20, 20)
        """
      And the model sketch.extrude(10)
      Then every backend warns about 2 pieces
