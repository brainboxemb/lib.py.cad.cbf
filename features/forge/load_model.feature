Feature: Load a model file

  @LOAD-01
  Rule: A model file only describes the shape; forge loads and builds it

    Scenario: Load without a backend
      # ---
      # description: Checks that a model file can be loaded and looked at without a CAD program.
      # ---
      Given a file loaded from examples/solid/operations/plate.py
      Then it is the same model as Box(60, 40, 10) - Cylinder(d=8, h=20) - Cylinder(d=8, h=20).move(x=15)

    @cad
    Scenario: The same file is built by every backend
      # ---
      # description: >-
      #   Checks that one file gives the same solid in both programs, without any change to it.
      # ---
      Given a file loaded from examples/solid/operations/plate.py
      Then every backend measures 1 solid
      And it lies between [-30, -20, -5] and [30, 20, 5]
      And its volume is 60*40*10 - 2*pi*4**2*10 mm3

  @LOAD-02
  Rule: A wrong model file is refused with the place of the mistake

    Scenario Outline: Refuse a wrong file
      # ---
      # description: >-
      #   Checks four mistakes: a wrong size, wrong Python, no model, and a model that is no
      #   solid. Where a line caused it, the message names that line.
      # ---
      When I load a file with
        """
        from cbf import Box
        <line>
        """
      Then the file is refused with "<message>"

      Examples:
        | line                 | message                                        |
        | model = Box(1, 0, 1) | model.py, line 2: width must be greater than 0 |
        | model = (            | model.py, line 2: '(' was never closed         |
        | size = 5             | model.py: name the final shape `model`         |
        | model = 5            | model.py: `model` must be a solid or a component, not int |

  @LOAD-03
  Rule: A model file can import another model file by its name

    Scenario Outline: Import a class from a file beside it, or from the model path
      # ---
      # description: >-
      #   Checks where a file can be. The model path is the folder models, and files in its
      #   folders count too. The file that is imported builds a `model` itself, and that one is
      #   not used.
      # ---
      Given models as the model path
      And a model file <file> with
        """
        from cbf import Box, Solid

        class Knob(Solid):
            width = 10
            def build(self):
                return Box(self.width, 10, 10)

        model = Knob()
        """
      When I load the model file plate/plate.py with
        """
        import knob
        model = knob.Knob(width=30)
        """
      Then it is the same model as Box(30, 10, 10)

      Examples:
        | file                 |
        | plate/knob.py        |
        | knob.py              |
        | parts/knob/knob.py   |

    Scenario: Without a model path only files beside it are found
      # ---
      # description: >-
      #   Checks that CBF does not look in folders that nobody named. The message is the one of
      #   Python.
      # ---
      Given a model file knob.py with
        """
        width = 10
        """
      When I load the model file plate/plate.py with
        """
        import knob
        """
      Then the file is refused with "plate.py, line 1: No module named 'knob'"

    Scenario: An imported file finds its own files first
      # ---
      # description: >-
      #   Checks that a file means the same when another file imports it. Both models have a
      #   file sizes.py, and each must get its own.
      # ---
      Given models as the model path
      And a model file knob/sizes.py with
        """
        width = 30
        """
      And a model file knob/knob.py with
        """
        from cbf import Box
        from sizes import width
        model = Box(width, 10, 10)
        """
      And a model file plate/sizes.py with
        """
        width = 99
        """
      When I load the model file plate/plate.py with
        """
        import sizes
        from knob import model
        """
      Then it is the same model as Box(30, 10, 10)

    Scenario: A changed file is read again
      # ---
      # description: >-
      #   Checks that nothing of the first load is left. Someone who changes a knob and builds
      #   the plate again must see the new knob.
      # ---
      Given a model file knob.py with
        """
        width = 10
        """
      And I load the model file plate.py with
        """
        import knob
        from cbf import Box
        model = Box(knob.width, 10, 10)
        """
      And a model file knob.py with
        """
        width = 30
        """
      When I load the model file plate.py with
        """
        import knob
        from cbf import Box
        model = Box(knob.width, 10, 10)
        """
      Then it is the same model as Box(30, 10, 10)

    Scenario Outline: A project beside the model names the folders to import from
      # ---
      # description: >-
      #   Checks a model in a workspace that uses a knob of the catalog beside it. The paths
      #   start at proj.yml, and the first folder that has the knob wins.
      # ---
      Given a model file catalog/knob/knob.py with
        """
        width = 30
        """
      And a model file old/knob.py with
        """
        width = 10
        """
      And a model file workspace/plate/proj.yml with
        """
        # Where the knobs are.
        import_paths:
          - ../../<first>  # this one wins
          - '../../<second>'
        """
      When I load the model file workspace/plate/plate.py with
        """
        import knob
        from cbf import Box
        model = Box(knob.width, 10, 10)
        """
      Then it is the same model as Box(<width>, 10, 10)

      Examples:
        | first   | second  | width |
        | catalog | old     | 30    |
        | old     | catalog | 10    |

    Scenario: A model that is imported keeps its own project
      # ---
      # description: >-
      #   Checks a lamp that uses a plate, which uses a knob. The lamp does not know where the
      #   knob is. The plate must be the same as when it is opened itself.
      # ---
      Given a model file catalog/knob.py with
        """
        width = 30
        """
      And a model file plate/proj.yml with
        """
        import_paths: [../catalog]
        """
      And a model file plate/plate.py with
        """
        import knob
        from cbf import Box
        model = Box(knob.width, 10, 10)
        """
      And a model file lamp/proj.yml with
        """
        import_paths: [../plate]
        """
      When I load the model file lamp/lamp.py with
        """
        from plate import model
        """
      Then it is the same model as Box(30, 10, 10)

    Scenario: A model of the catalog finds the others there
      # ---
      # description: >-
      #   Checks a luxury knob in the catalog that uses the usual knob, which has a folder of
      #   its own. The plate only names the catalog, and has another knob in its own folder.
      # ---
      Given a model file catalog/knob/knob.py with
        """
        width = 30
        """
      And a model file catalog/luxury/luxury.py with
        """
        import knob
        width = knob.width
        """
      And a model file plate/proj.yml with
        """
        import_paths: [../catalog]
        """
      And a model file plate/knob.py with
        """
        width = 10
        """
      When I load the model file plate/plate.py with
        """
        import luxury
        from cbf import Box
        model = Box(luxury.width, 10, 10)
        """
      Then it is the same model as Box(30, 10, 10)

    Scenario Outline: A wrong project gives advice
      # ---
      # description: >-
      #   Checks a word that is not known, and a folder that is not there. Without the reason,
      #   someone looks for the mistake in the model.
      # ---
      Given a model file plate/proj.yml with
        """
        <project>
        """
      When I load the model file plate/plate.py with
        """
        import knob
        """
      Then the file is refused with "<message>"

      Examples:
        | project                | message                                                           |
        | import_path: [../knob] | plate.py, line 1: proj.yml, line 1: only import_paths can be here |
        | import_paths: [away]   | proj.yml names a folder that is not there                         |
        | import_paths: []       | name its folder in proj.yml beside this file                      |

    Scenario Outline: The first folder of the model path wins
      # ---
      # description: >-
      #   Checks a knob that is in two folders, in both orders. Someone who works on a new
      #   version of a knob from the catalog must get the new one, and not an error.
      # ---
      Given <folders> as the model path
      And a model file workspace/new/knob.py with
        """
        width = 10
        """
      And a model file catalog/knob/knob.py with
        """
        width = 30
        """
      When I load the model file plate.py with
        """
        import knob
        from cbf import Box
        model = Box(knob.width, 10, 10)
        """
      Then it is the same model as Box(<width>, 10, 10)

      Examples:
        | folders               | width |
        | workspace and catalog | 10    |
        | catalog and workspace | 30    |

    Scenario: Refuse a name that can mean two files
      # ---
      # description: >-
      #   Checks two files in one folder of the model path, which have no order. CBF does not
      #   guess, but names both files.
      # ---
      Given models as the model path
      And a model file small/knob.py with
        """
        width = 10
        """
      And a model file large/knob.py with
        """
        width = 30
        """
      When I load the model file plate/plate.py with
        """
        import knob
        """
      Then the file is refused with "plate.py, line 1: import knob can mean"

  @LOAD-04
  Rule: A mistake in an imported file names the line in both files

    Scenario Outline: Name both lines
      # ---
      # description: >-
      #   Checks a wrong size that the model itself gave, and wrong Python in the other file.
      # ---
      Given models as the model path
      And a model file knob/knob.py with
        """
        from cbf import Cylinder

        def knob(bore):
            return <line>
        """
      When I load the model file plate/plate.py with
        """
        import knob

        model = knob.knob(bore=-1)
        """
      Then the file is refused with "<message>"

      Examples:
        | line                  | message                                                            |
        | Cylinder(d=bore, h=5) | plate.py, line 3: knob.py, line 4: diameter must be greater than 0 |
        | Cylinder(             | plate.py, line 1: knob.py, line 4: '(' was never closed            |
