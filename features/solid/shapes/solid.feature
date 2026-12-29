Feature: A shape of your own

  Background:
    Given the class
      """
      class Knob(Solid):
          diameter = 40
          bore = 10

          def build(self):
              head = Cylinder(d=self.diameter, h=16)
              hole = Cylinder(d=self.bore, h=20)
              self.top = head.top
              self.side = head.side
              self.wall = hole.side
              return head - hole


      class Plate(Solid):
          length = 60

          def build(self):
              plate = Box(self.length, 40, 10).at(z=5)
              self.top = plate.top
              self.side = plate.side
              return plate
      """

  @OWN-01
  Rule: The sizes are at the top of the class, and you give the ones that differ

    Scenario Outline: Give a size
      # ---
      # description: >-
      #   Checks that a size that is given replaces the one in the class, and that the others stay.
      #   The model is the same as one that is written without a class.
      # ---
      Given the model <model>
      Then it is the same model as <written out>

      Examples:
        | model                    | written out                                |
        | Knob()                   | Cylinder(d=40, h=16) - Cylinder(d=10, h=20) |
        | Knob(bore=12)            | Cylinder(d=40, h=16) - Cylinder(d=12, h=20) |
        | Knob(bore=12, diameter=50) | Cylinder(d=50, h=16) - Cylinder(d=12, h=20) |

    Scenario: A class that extends another own shape
      # ---
      # description: >-
      #   Changes one size and adds another one in a class that extends Knob. The bore still comes
      #   from Knob.
      # ---
      Given the class
        """
        class FlatKnob(Knob):
            diameter = 60
            cut = 5

            def build(self):
                return super().build() - Box(self.cut, 99, 99)
        """
      And the model FlatKnob(cut=8)
      Then it is the same model as Cylinder(d=60, h=16) - Cylinder(d=10, h=20) - Box(8, 99, 99)

    Scenario Outline: Refuse a size that is wrong
      # ---
      # description: >-
      #   Checks that a misspelled size, the name of a method and a wrong value are not ignored.
      # ---
      When I write <model>
      Then it is refused because "<message>"

      Examples:
        | model         | message                                                  |
        | Knob(boer=12) | A Knob has no size 'boer'. Sizes: diameter, bore.         |
        | Knob(build=1) | A Knob has no size 'build'                               |
        | Knob(bore=0)  | must be greater than 0                                   |

    Scenario: Refuse to change a size afterwards
      # ---
      # description: >-
      #   Sets a size of a knob that is made. The solid would stay the same, so it is refused.
      # ---
      When I load a file with
        """
        from cbf import Box, Solid
        class Plate(Solid):
            length = 60
            def build(self):
                return Box(self.length, 40, 10)
        model = Plate()
        model.length = 80
        """
      Then the file is refused with "model.py, line 7: You cannot change length of a Plate"

  @OWN-02
  Rule: A face that build() keeps is a face of the shape, and follows it

    Scenario Outline: A kept face is where the shape is
      # ---
      # description: >-
      #   Drills in the top of a plate after it was placed. The hole must be at the same place as in
      #   a box that is placed like that.
      # ---
      Given the shapes
        """
        box = Box(60, 40, 10, anchor=Anchor.BOTTOM)
        """
      And the model Plate()<placed>.hole(this.top, d=5, at=(20, 5))
      Then both programs make it like box<placed>.hole(this.top, d=5, at=(20, 5))

      Examples:
        | placed                              |
        | .move(x=100)                        |
        | .move(x=100).rotate(y=90)           |
        | .rotate(x=30).move(y=5).rotate(z=9) |
        | .copy().move(z=7)                   |
        | .mirror(Plane.YZ)                   |
        | .mirror(Plane.XY)                   |

    @cad
    Scenario Outline: Cut off the rim of the hole
      # ---
      # description: >-
      #   Measures the choice of an edge by the names in the class, wherever the knob is. Every rim
      #   is cut off for pi*(5 + 1/3) mm3.
      # ---
      Given the model <knob>.chamfer(1, Edges.between(this.top, this.wall))
      Then the total volume in every backend is <count>*(pi*16*(20**2 - 5**2) - pi*(5 + 1/3)) mm3

      Examples:
        | knob                             | count |
        | Knob()                           | 1     |
        | Knob().at(x=80).rotate(x=90)     | 1     |
        | Knob().at(x=80).mirror(Plane.YZ) | 1     |
        | Knob().pattern(Linear(3, x=50))  | 3     |

    @cad
    Scenario: Drill in a plate that was moved
      # ---
      # description: >-
      #   Measures that the hole is in the plate, and not where the plate was made.
      # ---
      Given the model Plate().at(x=100).hole(this.top, d=6, at=(20, 0))
      Then every backend measures 1 solid
      And its volume is 60*40*10 - pi*3**2*10 mm3

    @cad
    Scenario: The rim of one of two equal knobs
      # ---
      # description: >-
      #   Makes a second knob and joins both. The choice is about the first one only, so just one
      #   rim is cut off.
      # ---
      Given the shapes
        """
        first = Knob()
        second = first.copy().move(x=30)
        """
      And the model (first.copy().at(x=-50) + second.copy().at(x=50) + first).chamfer(1, Edges.between(first.top, first.wall))
      Then the total volume in every backend is 3*pi*16*(20**2 - 5**2) - pi*(5 + 1/3) mm3

    Scenario: A side that was rounded later
      # ---
      # description: >-
      #   Rounds an edge of a plate after it was made. The side then has the round corner too, as
      #   for a box, so the whole rim is chosen.
      # ---
      Given the class
        """
        class Block(Solid):
            def build(self):
                block = Box(60, 40, 20)
                self.top, self.side = block.top, block.side
                self.left, self.front = block.left, block.front
                return block
        """
      And the shapes
        """
        own = Block().fillet(5, Edges.between(this.left, this.front))
        box = Box(60, 40, 20)
        box = box.fillet(5, Edges.between(this.left, this.front))
        """
      And the model own.chamfer(1, Edges.between(this.side, this.top))
      Then both programs make it like box.chamfer(1, Edges.between(this.side, this.top))

    Scenario: A face of an own shape in another own shape
      # ---
      # description: >-
      #   Keeps a face of a knob in a class that uses two knobs. The name must lead to the same
      #   edge as when the solids are written out.
      # ---
      Given the class
        """
        class Pair(Solid):
            def build(self):
                right = Knob().at(x=50)
                self.top, self.rim = right.top, right.wall
                return Knob().at(x=-50) + right
        """
      And the shapes
        """
        left = Cylinder(d=40, h=16).at(x=-50, y=9) - Cylinder(d=10, h=20).at(x=-50, y=9)
        head = Cylinder(d=40, h=16).at(x=50, y=9)
        hole = Cylinder(d=10, h=20).at(x=50, y=9)
        """
      And the model Pair().move(y=9).chamfer(1, Edges.between(this.top, this.rim))
      Then both programs make it like (left + (head - hole)).chamfer(1, Edges.between(head.top, hole.side))

    Scenario Outline: Refuse a face that is not there
      # ---
      # description: >-
      #   Checks that a name that build() did not keep is refused, for an own shape, a basic shape
      #   and a combined solid.
      # ---
      When I write <model>
      Then it is refused because "<message>"

      Examples:
        | model                                       | message                        |
        | Knob().hole(this.lid, d=5)                  | A Knob has no face 'lid'       |
        | Knob().hole(this.left, d=5)                 | A Knob has no left             |
        | Box(9, 9, 9).hole(this.wall, d=5)           | A Box has no face 'wall'       |
        | (Knob() + Box(9, 9, 9)).hole(this.wall, d=5) | A Solid has no face 'wall'    |

  @OWN-03
  Rule: Only faces can be kept

    Scenario Outline: Refuse something else
      # ---
      # description: >-
      #   Checks that build() cannot keep a solid, which would not follow the shape, and no face
      #   with a name that is in use. A name with _ is for build() itself.
      # ---
      When I load a file with
        """
        from cbf import Box, Solid, this
        class Plate(Solid):
            length = 60
            def build(self):
                plate = Box(self.length, 40, 10)
                <line>
                return plate
        model = Plate()
        """
      Then the file is refused with "<message>"

      Examples:
        | line                     | message                                       |
        | self.plate = plate       | self.plate is not a face                      |
        | self.top = this.top      | self.top is not a face                        |
        | self.length = plate.left | already has something else with the name 'length' |
        | self.hole = plate.left   | already has something else with the name 'hole'   |
        | self.inside = plate.left | already has something else with the name 'inside' |

    Scenario: Keep a solid for build() itself
      # ---
      # description: Checks that a name with _ can hold a solid, for the other methods of the class.
      # ---
      Given the class
        """
        class Slab(Solid):
            def build(self):
                self._slab = Box(9, 9, 9)
                return self._slab
        """
      And the model Slab()
      Then it is the same model as Box(9, 9, 9)

  @OWN-04
  Rule: build() returns one solid, in a space of its own

    Scenario: The origin is that of build()
      # ---
      # description: >-
      #   Places a plate that build() itself moved up. It keeps that height, because at places the
      #   origin of the class and not that of the box in it.
      # ---
      Given the model Plate().at(x=100)
      Then it is the same model as Box(60, 40, 10).at(z=5).move(x=100)

    Scenario Outline: Refuse a class without a solid
      # ---
      # description: >-
      #   Checks a class that has no build(), one that forgets return, and one that returns a cut
      #   without a size.
      # ---
      Given the class
        """
        class Empty(Solid):
            size = 1

        class Forgets(Solid):
            def build(self):
                Box(9, 9, 9)

        class Opening(Solid):
            def build(self):
                with Sketch(Plane.XY) as drawing:
                    Circle(d=5)
                return drawing.extrude(through_all=True)
        """
      When I write <model>
      Then it is refused because "<message>"

      Examples:
        | model     | message                                              |
        | Solid()   | Solid needs a method build()                         |
        | Empty()   | Empty needs a method build()                         |
        | Forgets() | build() of Forgets must return a solid, not NoneType |
        | Opening() | You can only cut with it                             |

  @OWN-05
  Rule: A hollow shape of your own has an inside, with the faces that build() kept

    Background:
      Given the class
        """
        class Vent(Solid):
            def build(self):
                block = Box(90, 60, 30)
                pipe = Cylinder(d=20, h=40)
                self.top, self.floor, self.wall = block.top, block.bottom, pipe.side
                return block - pipe


        class Tray(Solid):
            def build(self):
                tray = Box(90, 60, 30).shell(2, open=this.top)
                self.top, self.floor = tray.top, tray.inside.bottom
                return tray - Cylinder(d=8, h=99)
        """

    @cad
    Scenario Outline: Hollow a shape that build() combined
      # ---
      # description: >-
      #   Leaves walls of 2 mm in a block with a pipe through it. The pipe gets a wall too, so
      #   it is 24 wide outside. Then it works on the faces inside, by the names in the class.
      # ---
      Given the model Vent().at(x=9).shell(2, open=this.top)<then>
      Then every backend measures 1 solid
      And its volume is (5400 - 100*pi)*30 - (86*56 - 144*pi)*28 <change> mm3

      Examples:
        | then                                                        | change                         |
        |                                                             | - 0                            |
        | .hole(this.inside.floor, d=4, at=(30, 10))                  | - pi*2**2*2                    |
        | .chamfer(0.5, Edges.between(this.inside.wall, this.top))    | - pi*(12*0.25 - 0.5**3/3)      |
        | .rotate(x=40).chamfer(0.5, Edges.between(this.wall, this.top)) | - pi*(10*0.25 + 0.5**3/3)   |

    @cad
    Scenario: Keep a face of the inside
      # ---
      # description: >-
      #   Drills in the floor of a tray that build() itself made hollow, after the tray was moved.
      # ---
      Given the model Tray().at(y=70).hole(this.floor, d=4, at=(30, 10))
      Then every backend measures 1 solid
      And its volume is 90*60*30 - 86*56*28 - pi*4**2*2 - pi*2**2*2 mm3

    Scenario Outline: Refuse an inside that is not there
      # ---
      # description: >-
      #   Checks the open face, a shape that is not hollow, and a name that build() did not keep.
      # ---
      When I write <model>
      Then it is refused because "<message>"

      Examples:
        | model                                                        | message                            |
        | Vent().shell(2, open=this.top).hole(this.inside.top, d=4)    | The top of this Vent is open       |
        | Vent().hole(this.inside.floor, d=4)                          | This Vent has no inside            |
        | Vent().shell(2).hole(this.inside.lid, d=4)                   | A Vent has no face 'lid'           |
        | Box(9, 9, 9).shell(1).hole(this.inside.lid, d=4)             | A Box has no face 'lid'            |

    Scenario: Refuse the inside of a face that is inside already
      # ---
      # description: >-
      #   Keeps the floor inside a tray and asks for its inside. There is no face behind it.
      # ---
      Given the class
        """
        class Bin(Solid):
            def build(self):
                bin = Box(90, 60, 30).shell(2, open=this.top)
                self.floor = bin.inside.bottom
                return bin
        """
      When I write Bin().hole(this.inside.floor, d=4)
      Then it is refused because "The floor of this Bin is a face inside already"

    @cad
    Scenario: Only the open face itself has no inside
      # ---
      # description: >-
      #   Opens the top of one of two blocks beside each other. The top of the other block is
      #   closed, so it does have an inside to drill from. The wall between them only stands above
      #   the low block: below it the hollow is 76 long, and above it 36.
      # ---
      Given the class
        """
        class Steps(Solid):
            def build(self):
                low = Box(40, 40, 20, anchor=Anchor.BOTTOM)
                high = Box(40, 40, 30, anchor=Anchor.BOTTOM).at(x=40)
                self.low, self.high = low.top, high.top
                return low + high
        """
      And the model Steps().shell(2, open=this.low).hole(this.inside.high, d=4)
      Then every backend measures 1 solid
      And its volume is 40*40*50 - 76*36*18 - 36*36*8 - pi*2**2*2 mm3
