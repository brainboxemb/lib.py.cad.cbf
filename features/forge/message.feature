Feature: Read along with the commands
  # ---
  # api: [API-MESSAGE, API-SOLIDCRAFT, API-MITCAD]
  # ---

  @MESSAGE-01
  Rule: A caller can see every command and question, with its answer

    @cad
    Scenario: Read along with a model that needs commands and questions
      # ---
      # description: >-
      #   Checks that the caller gets both kinds of messages, each with its answer. Rounding
      #   an edge needs questions, because CBF first has to find that edge.
      # ---
      Given the model Box(60, 40, 10).fillet(2, Edges.around(Box(60, 40, 10).top))
      Then every backend passes on what it builds and what it asks

    @cad
    Scenario: Read along with a command that is refused
      # ---
      # description: >-
      #   Checks that the caller also gets the command that went wrong, with the reason. That
      #   is the one that a user wants to see.
      # ---
      Given the model Box(60, 40, 10).fillet(50, Edges.around(Box(60, 40, 10).top))
      Then the last command that every backend passes on has an error
