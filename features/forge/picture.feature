Feature: Take a picture of a design

  @BUILD-02
  Rule: A CAD program can give a picture of the design

    @cad
    Scenario: Take a picture
      # ---
      # description: >-
      #   Checks that each program returns a real PNG file. It does not check what is on the
      #   picture.
      # ---
      Given a file loaded from examples/solid/operations/plate.py
      Then every backend gives a PNG picture
