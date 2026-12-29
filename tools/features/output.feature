Feature: Output of a test run

  @OUT-01
  Rule: Output goes to the branch of its own target and replaces what was there

    Scenario Outline: Write to the output branch
      # ---
      # description: >-
      #   Checks which branch and which files the output of a pull request and of main gets, and
      #   that no other branch is touched.
      # ---
      Given the output of <target> with the example plate
      When the output is written
      Then the branch <branch> has the files about.json, index.html, solid/chosen/model.json
      And no other branch exists

      Examples:
        | target | branch     |
        | 12     | build/pr-12 |
        | main   | build/main |

    Scenario: New output replaces old output
      # ---
      # description: Checks that a file of an earlier run does not stay behind on the branch.
      # ---
      Given the branch build/pr-12 with the file old.html
      And the output of 12 with the example plate
      When the output is written
      Then the branch build/pr-12 has the files about.json, index.html, solid/chosen/model.json

  @OUT-02
  Rule: The target is a pull request number or main, nothing else

    Scenario Outline: Refuse another target
      # ---
      # description: >-
      #   Checks that a wrong name cannot write to another branch or outside its folder.
      # ---
      Given the output of <target> with the example plate
      Then the output is refused because "Give a pull request number or main"

      Examples:
        | target    |
        | gh-pages  |
        | 0         |
        | 12/../../ |

  @OUT-03
  Rule: Output holds only the examples that were built, with their problems

    Scenario: Leave out an example that was not chosen
      # ---
      # description: >-
      #   Builds only one of the examples. The page may not show the other one as if it was built
      #   too.
      # ---
      Given the output of 12 with the example plate
      When the output is written
      Then the page on build/pr-12 shows plate
      And the page on build/pr-12 does not show cube

    Scenario: Keep the problem of an example
      # ---
      # description: Checks that an example that failed is still on the page, with the reason.
      # ---
      Given the output of 12 with the example plate that failed with "no tool"
      When the output is written
      Then the page on build/pr-12 shows no tool

  @OUT-04
  Rule: Files of a pull request are only read, and links between them are refused
    # ---
    # notes: >-
    #   A link could put another file of the machine on the page.
    # ---

    Scenario: Refuse a symbolic link
      # ---
      # description: Checks that a pull request with a link to another file is refused as a whole.
      # ---
      Given a pull request with a link examples/plate.py to another file
      Then the output is refused because "plate.py is a symbolic link"

  @PUB-01
  Rule: Publishing puts all output on gh-pages, with an overview

    Scenario: Publish main and two pull requests
      # ---
      # description: >-
      #   Checks that every output gets a folder of its own, and that the overview names them with
      #   main first.
      # ---
      Given written output of 9, main and 12
      When I publish
      Then the branch gh-pages has the files .nojekyll, index.html, main/index.html, main/solid/chosen/model.json, pr-12/index.html, pr-12/solid/chosen/model.json, pr-9/index.html, pr-9/solid/chosen/model.json
      And the overview lists main, pr-12, pr-9 in that order

    Scenario: Output that is gone disappears from the site
      # ---
      # description: >-
      #   Publishes, deletes one output branch and publishes again. The site may not keep the old
      #   page.
      # ---
      Given written output of 9, main and 12
      And I publish
      And the branch build/pr-9 is deleted
      When I publish
      Then the overview lists main, pr-12 in that order

    Scenario: Refuse to publish an empty site
      # ---
      # description: >-
      #   Checks that publishing without any output does not replace the site with an empty one.
      # ---
      When I publish
      Then the output is refused because "There is no output to publish yet"

  @PUB-02
  Rule: Text from a pull request is shown as text, never run as code

    Scenario: An example title with HTML
      # ---
      # description: >-
      #   Gives an example a title with a script in it. The page must show that text and not run
      #   it.
      # ---
      Given the output of 12 with the example <script>
      When the output is written
      And I publish
      Then the page on gh-pages shows &lt;script&gt;
      And the page on gh-pages does not show <script>
