Feature: List the files that a model uses

  @LIST-01
  Rule: A list has every file that a run would read, and runs none of them

    Scenario: A file that another file imports
      # ---
      # description: >-
      #   Checks which file uses which. The plate finds a folder with its project, and the knob
      #   finds its sizes beside itself. Modules of Python and CBF are left out. The last line
      #   of the plate would stop a run.
      # ---
      Given a model file catalog/sizes.py with
        """
        width = 30
        """
      And a model file catalog/knob.py with
        """
        import math
        from sizes import width
        """
      And a model file plate/proj.yml with
        """
        import_paths: [../catalog]
        """
      When I list the files of plate/plate.py with
        """
        from cbf import Box
        import knob

        def later():
            import sizes

        raise SystemExit
        """
      Then the list is
        | file             | project        | imports                                       |
        | plate/plate.py   | plate/proj.yml | 2 catalog/knob.py, 5 catalog/sizes.py |
        | catalog/knob.py  |                | 2 catalog/sizes.py                            |
        | catalog/sizes.py |                |                                               |

    Scenario: Two files that import each other
      # ---
      # description: Checks that the list ends, and has each file once.
      # ---
      Given a model file knob.py with
        """
        import plate
        """
      When I list the files of plate.py with
        """
        import knob
        """
      Then the list is
        | file     | project | imports    |
        | plate.py |         | 1 knob.py  |
        | knob.py  |         | 1 plate.py |

  @LIST-02
  Rule: A mistake is part of the list, and the other files are still there

    Scenario Outline: An import that finds no file
      # ---
      # description: >-
      #   Checks a name that is nowhere, one that two files have, a mistake in the project, and
      #   an import that CBF does not know. The file after it must still be in the list.
      # ---
      Given a model file small/ring.py with
        """
        width = 10
        """
      And a model file large/ring.py with
        """
        width = 30
        """
      And a model file knob.py with
        """
        width = 20
        """
      And a model file proj.yml with
        """
        <project>
        """
      When I list the files of plate.py with
        """
        <line>
        import knob
        """
      Then the import on line 1 says "<message>"
      And the import on line 2 is knob.py

      Examples:
        | project           | line               | message                                     |
        | import_paths: []  | import away        | No module named 'away'. If it is a model    |
        | import_paths: [.] | import ring        | import ring can mean                        |
        | folders: [.]      | import ring        | proj.yml, line 1: only import_paths         |
        | import_paths: []  | from . import ring | starts with a dot                           |

    Scenario Outline: A file with a mistake in the text
      # ---
      # description: >-
      #   Checks that the message has the line, and that the model above it keeps its imports.
      # ---
      Given a model file knob.py with
        """
        width = 20
        height = (
        """
      When I list the files of plate.py with
        """
        import knob
        """
      Then the import on line 1 is knob.py
      And <file> has the problem "<message>"

      Examples:
        | file    | message                               |
        | knob.py | knob.py, line 2: '(' was never closed |
