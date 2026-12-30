Feature: Components

  @COMPONENT-01
  Rule: What you make in the block belongs to the component, unless you use it in another solid

    Scenario Outline: What a component holds
      # ---
      # description: >-
      #   Writes a few lines in the block of a component, and looks which solids are in it. A solid
      #   that is used in another one is not in it, and one that is left over is.
      # ---
      When I load a file with
        """
        from cbf import *
        plate, hole = Box(60, 40, 10), Cylinder(d=8, h=20)
        class Post(Solid):
            def build(self):
                return Box(9, 9, 60) - Cylinder(d=5, h=99)
        with Component("Part") as model:
            <lines>
        """
      Then the component holds <solids>

      Examples: Made in the block
        | lines                                              | solids                                   |
        | Box(9, 9, 9); Sphere(d=9)                          | Box(9, 9, 9), Sphere(d=9)                |
        | Box(9, 9, 9) - Sphere(d=5)                         | Box(9, 9, 9) - Sphere(d=5)               |
        | Box(9, 9, 9) + Sphere(d=5)                         | Box(9, 9, 9) + Sphere(d=5)               |
        | Box(9, 9, 9) & Sphere(d=5)                         | Box(9, 9, 9) & Sphere(d=5)               |
        | Box(9, 9, 9).at(x=5).move(z=2)                     | Box(9, 9, 9).at(x=5).move(z=2)           |
        | Box(9, 9, 9).pattern(Linear(2, x=20))              | Box(9, 9, 9).pattern(Linear(2, x=20))    |
        | b = Box(9, 9, 9); b.fillet(1, Edges.around(b.top)) | Box(9, 9, 9).fillet(1, Edges.around(this.top)) |
        | b = Box(9, 9, 9); b.shell(1); Sphere(d=1)          | Box(9, 9, 9).shell(1), Sphere(d=1)       |
        | b = Box(9, 9, 9); b.hole(b.top, d=2)               | Box(9, 9, 9).hole(this.top, d=2)         |

      Examples: A second solid
        | lines                                              | solids                                   |
        | b = Box(9, 9, 9); b.copy().at(x=20)                | Box(9, 9, 9), Box(9, 9, 9).at(x=20)      |
        | b = Box(9, 9, 9).at(x=9); b.mirror(Plane.YZ)       | Box(9, 9, 9).at(x=9), Box(9, 9, 9).at(x=9).mirror(Plane.YZ) |

      Examples: With solids from before the block
        | lines                                              | solids                                   |
        | plate - hole                                       | Box(60, 40, 10) - Cylinder(d=8, h=20)    |
        | plate.copy()                                       | Box(60, 40, 10)                          |
        | plate.at(x=5); Sphere(d=9)                         | Sphere(d=9)                              |

      Examples: A shape of your own
        | lines                                              | solids                                   |
        | Post()                                             | Box(9, 9, 60) - Cylinder(d=5, h=99)      |

    Scenario: A block in a block leaves what the outer one made
      # ---
      # description: >-
      #   Uses a plate of the outer component in the inner one. The plate itself must stay in the
      #   outer component.
      # ---
      When I load a file with
        """
        from cbf import Box, Component, Cylinder
        with Component("Outer") as model:
            plate = Box(60, 40, 10)
            with Component("Inner"):
                plate - Cylinder(d=8, h=20)
        """
      Then SolidCraft uses component.create, solid.box, component.create, solid.box, solid.cylinder, component.activate

    Scenario Outline: Refuse a component that is not right
      # ---
      # description: >-
      #   Checks each mistake with the block: nothing in it, no block at all, a use
      #   that is too early, something without a size, and a component where only one solid fits.
      # ---
      When I load a file with
        """
        from cbf import Box, Circle, Component, Plane, Sketch, Solid
        with Sketch(Plane.XY) as round: Circle(d=8)
        class Post(Solid):
            def build(self):
                with Component("Post"): Box(9, 9, 60)
        <code>
        """
      Then the file is refused with "<reason>"

      Examples:
        | code                                                            | reason                          |
        | with Component("A") as model: pass                              | Nothing is made in component 'A' |
        | model = Component("A")                                          | Component 'A' is not finished   |
        | with Component("A") as model: Component("B")                    | Component 'B' is not finished   |
        | with Component("A") as a: Box(9, 9, 9); a.at(x=5)               | use the component after it      |
        | with Component("A") as a: Box(9, 9, 9); a.copy()                | use the component after it      |
        | with Component("A") as model: round.extrude(through_all=True)   | You can only cut with it        |
        | model = Post()                                                  | build() returns one solid       |

    Scenario: Refuse a second block
      # ---
      # description: >-
      #   Opens a component again after its block. The solids of both blocks would be one part, and
      #   what was made with the first block would not have them.
      # ---
      When I load a file with
        """
        from cbf import Box, Component
        with Component("A") as model: Box(9, 9, 9)
        with model: Box(5, 5, 5)
        """
      Then the file is refused with "has a with block already"

    Scenario: A mistake in a component does not leave it open
      # ---
      # description: >-
      #   Makes a mistake in the block of a component. What is made after that must not go to that
      #   component.
      # ---
      When I load a file with
        """
        from cbf import Box, Component, InvalidModelError
        with Component("B") as model:
            try:
                with Component("Wrong"): Box(0, 1, 1)
            except InvalidModelError:
                pass
        """
      Then the file is refused with "Component 'Wrong' is not finished"
      When I load a file with
        """
        from cbf import Box, Component
        with Component("A") as model:
            Box(9, 9, 9)
        """
      Then the component holds Box(9, 9, 9)

  @COMPONENT-02
  Rule: Components with the same name are one part, at more than one place

    @cad
    Scenario Outline: One part with two places
      # ---
      # description: >-
      #   Makes the same post twice, with copy and with two equal blocks. There must be two solids
      #   in the design. A STEP file holds the shape of every part once, so there it must be one.
      # probes: [PROBE-COMPONENT-01, PROBE-COMPONENT-02]
      # ---
      When I load a file with
        """
        from cbf import Box, Component
        def post():
            with Component("Post") as post: Box(10, 10, 60)
            return post
        with Component("Fence") as model:
            first = post()
            second = <second>.at(x=100)
        """
      Then every backend measures 2 solids
      And together they lie between [-5, -5, -30] and [105, 5, 30]
      And the total volume is 2*10*10*60 mm3
      And every backend saves a STEP file with 1 solids

      Examples:
        | second       |
        | first.copy() |
        | post()       |

    Scenario: Another way to write the same part
      # ---
      # description: >-
      #   Writes the place of a solid in two ways, on different lines. The solid is the same, so it
      #   is one part.
      # ---
      When I load a file with
        """
        from cbf import Box, Component
        with Component("Fence") as model:
            with Component("Post"): Box(9, 9, 60).at(z=30)
            with Component("Post"): Box(9, 9, 60).move(z=10).move(z=20)
        """
      Then SolidCraft uses component.create, component.create, solid.box, occurrence.copy, occurrence.move, component.activate
      And MitCAD uses activate_component, delete_occurrence, create_component, create_component, box, activate_component, copy_occurrence, activate_component

    @cad
    Scenario Outline: Refuse two different parts with one name
      # ---
      # description: >-
      #   Uses a name twice for different parts, beside each other and in each other. The message
      #   begins with the line of the last one.
      # ---
      When I load a file with
        """
        from cbf import Box, Component
        with Component("Fence") as model:
            with Component("<name>"): Box(9, 9, 60)
            with Component("Post"): Box(9, 9, <height>)
        """
      Then every backend refuses because <reason>

      Examples:
        | name  | height | reason                                        |
        | Post  | 70     | model.py:4: This component 'Post' differs from  |
        | Fence | 60     | model.py:2: This component 'Fence' differs from |

  @COMPONENT-03
  Rule: A component has a name that both programs can use

    Scenario Outline: Refuse a name
      # ---
      # description: >-
      #   Checks that a missing name, one that is too long, and the name that a program gives to the
      #   design itself are refused.
      # probes: [PROBE-COMPONENT-01, PROBE-COMPONENT-02]
      # ---
      When I write Component(<name>)
      Then it is refused because "<message>"

      Examples:
        | name      | message                    |
        | ""        | A component needs a name   |
        | "  "      | A component needs a name   |
        | 5         | A component needs a name   |
        | "Root"    | uses the name 'Root' for the design itself |
        | "x" * 129 | at most 128 characters, and this one has 129 |

    @cad
    Scenario: A name that looks like a number of the program
      # ---
      # description: >-
      #   Gives components names that the programs use as numbers for components. Every solid must
      #   still be in its own component, and the copies must be of the right one.
      # probes: [PROBE-COMPONENT-01, PROBE-COMPONENT-02]
      # ---
      When I load a file with
        """
        from cbf import Box, Component
        with Component("C3") as model:
            with Component("2") as two: Box(1, 1, 1)
            with Component("C2") as other: Box(2, 2, 2).at(x=10)
            with Component("1/a:1"): Box(3, 3, 3).at(x=20)
            two.copy().at(y=20)
            other.copy().at(y=20)
        """
      Then every backend measures 5 solids
      And together they lie between [-0.5, -1.5, -1.5] and [21.5, 21, 1.5]
      And the total volume is 2*1 + 2*8 + 27 mm3

  @COMPONENT-04
  Rule: You change a solid in the block, and not a component from the outside
    # ---
    # notes: >-
    #   MitCAD refuses this. SolidCraft makes a separate part of the one that is cut, and rounds
    #   the edges of all of them.
    # ---

    Scenario Outline: Refuse to change a component
      # ---
      # description: >-
      #   Uses operators and methods of a solid on a component. The message says where to do it.
      # probes: [PROBE-COMPONENT-01, PROBE-COMPONENT-02]
      # ---
      When I load a file with
        """
        from cbf import *
        with Component("Post") as post: Box(9, 9, 60)
        with Component("Foot") as foot: Box(20, 20, 9)
        box = Box(5, 5, 5)
        model = <code>
        """
      Then the file is refused with "'Post' is a component, and <what>"

      Examples:
        | code                             | what                    |
        | post - box                       | +, - and & work on solids |
        | box - post                       | +, - and & work on solids |
        | post + foot                      | +, - and & work on solids |
        | box & post                       | +, - and & work on solids |
        | post.fillet(1)                   | fillet works on a solid |
        | post.pattern(Linear(3, x=20))    | pattern works on a solid |
        | post.mirror(Plane.YZ)            | mirror works on a solid |

  @COMPONENT-05
  Rule: at, move and rotate place the component itself, around the origin of its block

    @cad
    Scenario: Turn a component in a component
      # ---
      # description: >-
      #   Turns a pin in an arm, and then the arm. The box is 10 x 20 x 30 with a corner at the
      #   origin, so both turns show in the outer sizes.
      # ---
      When I load a file with
        """
        from cbf import Box, Component
        with Component("Arm") as model:
            with Component("Pin") as pin: Box(10, 20, 30).at(5, 10, 15)
            pin.at(x=100).rotate(z=90)
        model.rotate(x=90).move(z=5)
        """
      Then every backend measures 1 solid
      And it lies between [80, -30, 5] and [100, 0, 15]
      And its volume is 10*20*30 mm3

    @cad
    Scenario: Work with faces and edges in components that are placed
      # ---
      # description: >-
      #   Rounds, drills and cuts in a component that is in another one, and places both. CBF must
      #   still find the faces, and the copies must have them too.
      # ---
      When I load a file with
        """
        from cbf import Box, Circle, Component, Edges, Sketch, this
        with Component("Row") as model:
            with Component("Block") as block:
                body = Box(20, 20, 20).at(x=50)
                with Sketch(body.front) as window: Circle(d=4)
                body = body.chamfer(2, Edges.between(this.top, this.right))
                body = body.hole(this.top, d=6, depth=5)
                body - window.extrude(-20)
            block.rotate(z=45).at(y=30)
            block.copy().at(y=90)
        model.at(z=10)
        """
      Then every backend measures 2 solids
      And the total volume is 2*(20**3 - 2*20 - 5*pi*3**2 - 20*pi*2**2) mm3

    @cad
    Scenario: Place a component with components in it again
      # ---
      # description: >-
      #   Copies a pair of posts. The posts in the copy move along with it.
      # ---
      When I load a file with
        """
        from cbf import Box, Component
        with Component("Fence") as model:
            with Component("Pair") as pair:
                with Component("Post") as post: Box(10, 10, 60)
                post.copy().at(x=50)
            pair.copy().at(y=100)
        """
      Then every backend measures 4 solids
      And together they lie between [-5, -5, -30] and [55, 105, 30]
      And the total volume is 4*10*10*60 mm3
      And every backend saves a STEP file with 1 solids

  @COMPONENT-08
  Rule: A component gives its color to its own solids, at every place

    @cad
    Scenario: Three colors on a picture
      # ---
      # description: >-
      #   Makes a red box with a green one in it as a component, and a blue one of a class, and
      #   takes a picture. The red component must not color the green one. One name is a number,
      #   because SolidCraft can read that as the number of another component.
      # probes: [PROBE-MATERIAL-01, PROBE-MATERIAL-02]
      # ---
      When I load a file with
        """
        from cbf import Box, Component, Solid, component
        class Post(Solid):
            def build(self):
                return Box(20, 20, 20)
        with Component("Row") as model:
            with Component("Red", color="#ff0000"):
                Box(20, 20, 20)
                with Component("1", color="#00FF00"): Box(20, 20, 20).at(x=30)
            component(Post, color="#0000ff")().at(x=60)
        """
      Then every picture shows the colors red, green, blue

    @cad
    Scenario: A component without a color
      # ---
      # description: >-
      #   Makes a component without a color in a red one. It is a lot larger, and hides the red
      #   one, so no color may be on the picture.
      # ---
      When I load a file with
        """
        from cbf import Box, Component
        with Component("Red", color="#ff0000") as model:
            Box(1, 1, 1)
            with Component("Gray"): Box(50, 50, 50)
        """
      Then every picture shows no colors

    Scenario Outline: Refuse a color
      # ---
      # description: >-
      #   Checks that a color has one way to write it, also for a class. A component with only
      #   components in it would not show its color, so that is refused as well.
      # ---
      When I load a file with
        """
        from cbf import Box, Component, Solid, component
        class Post(Solid):
            def build(self):
                return Box(20, 20, 20)
        <code>
        """
      Then the file is refused with "<reason>"

      Examples:
        | code                                              | reason                                    |
        | with Component("A", color="red") as model: Box(9, 9, 9) | color must be like '#ff8800', got 'red' |
        | with Component("A", color="#f80") as model: Box(9, 9, 9) | color must be like '#ff8800', got '#f80' |
        | component(Post, color=0xff8800)                   | color must be like '#ff8800', got 16746496 |
        | with Component("A", color="#ff8800") as model: component(Post)() | has only components in it |

    Scenario: Refuse one part with two colors
      # ---
      # description: >-
      #   Uses the same name for a red and a blue box. All places of a part have one color, so
      #   these are two parts.
      # ---
      When I load a file with
        """
        from cbf import Box, Component
        with Component("Pair") as model:
            with Component("Box", color="#ff0000"): Box(9, 9, 9)
            with Component("Box", color="#0000ff"): Box(9, 9, 9)
        """
      Then it cannot be translated because "This component 'Box' differs from the one of"

  @COMPONENT-12
  Rule: The color and the material of a component can change after it is made

    Scenario Outline: Set the color or the material later
      # ---
      # description: >-
      #   Changes a post before and after it is used in a fence, by itself and by its copy. The
      #   fence must be the same as when the post had the look from the start.
      # ---
      Given the class
        """
        def fence(change=None, moment=None, **look):
            with Component("Fence") as fence:
                with Component("Post", **look) as post:
                    Box(9, 9, 60)
                if moment == "before":
                    change(post)
                second = post.copy().at(x=50)
            if moment == "after":
                change(second)
            return fence
        def orange(post):
            post.color = "#FF8800"
        def steel(post):
            post.material = Materials.STEEL
        def plain(post):
            post.color = None
        """
      And the model fence(<change>)
      Then it is the same model as fence(<look>)

      Examples:
        | change                              | look                      |
        | orange, "before"                    | color="#ff8800"           |
        | orange, "after"                     | color="#ff8800"           |
        | orange, "after", color="#0000ff"    | color="#ff8800"           |
        | plain, "after", color="#0000ff"     | color=None                |
        | steel, "after", color="#0000ff"     | color="#0000ff", material=Materials.STEEL |

    @cad
    Scenario: Two components that get their color later
      # ---
      # description: >-
      #   Makes two components, puts them in a design, and gives each a color after that. Both
      #   colors must be on the picture.
      # ---
      When I load a file with
        """
        from cbf import Box, Component
        with Component("Pair") as model:
            with Component("A") as a: Box(20, 20, 20)
            with Component("B") as b: Box(20, 20, 20).at(x=30)
        a.color = "#ff0000"
        b.color = "#0000ff"
        """
      Then every picture shows the colors red, blue

    Scenario Outline: Refuse a look that is wrong
      # ---
      # description: >-
      #   Checks that setting a look later has the same rules as giving it at the start.
      # ---
      When I load a file with
        """
        from cbf import Box, Component
        with Component("Outer") as model:
            with Component("Inner") as inner: Box(9, 9, 9)
        <code>
        """
      Then the file is refused with "<reason>"

      Examples:
        | code                    | reason                                  |
        | inner.color = "red"     | color must be like '#ff8800', got 'red' |
        | inner.material = "PETG" | material must be a Material             |
        | model.color = "#ff8800" | has only components in it               |

    Scenario: A place that changes later
      # ---
      # description: >-
      #   Moves a part after the block around it ended. Unlike a color, that does not change the
      #   component that was finished.
      # ---
      When I load a file with
        """
        from cbf import Box, Component
        with Component("Outer") as model:
            with Component("Inner") as inner: Box(9, 9, 9)
        inner.at(x=50)
        """
      Then SolidCraft uses component.create, component.create, solid.box, component.activate
