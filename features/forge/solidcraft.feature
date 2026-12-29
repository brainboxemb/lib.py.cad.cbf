Feature: Build in a SolidCraft that is already open

  @OPEN-01
  Rule: CBF builds in the new design of a given session, and leaves the session open

    @cad
    Scenario: Build in a new design
      # ---
      # description: >-
      #   Starts SolidCraft itself, as another program would, and gives that session to CBF.
      #   Afterwards the test measures with its own session. That works only when CBF built
      #   in that design and did not close it.
      # ---
      Given the model Box(60, 40, 10) - Cylinder(d=8, h=20)
      Then CBF builds a solid of 60*40*10 - pi*4**2*10 mm3 in an open SolidCraft

  @OPEN-02
  Rule: CBF does not touch a design that is not new

    @cad
    Scenario Outline: Refuse a design that holds work
      # ---
      # description: >-
      #   Puts something in the open design before CBF gets the session. CBF must refuse it,
      #   and the design must be exactly the same afterwards.
      # notes: >-
      #   After an undo the design is empty, but the user can still redo the step. Building
      #   there would take that away.
      # probes: [PROBE-OPEN-01]
      # ---
      Given the model Box(60, 40, 10)
      Then CBF refuses an open SolidCraft design with <work>

      Examples:
        | work                  |
        | a box                 |
        | only a sketch         |
        | a box that was undone |
