Feature: Output of a test run

  @OUT-01
  Rule: Output goes to the branch of its own target and replaces what was there

    Scenario Outline: Write to the output branch
      Given the output of <target> with the example plate
      When the output is written
      Then the branch <branch> has the files about.json, index.html, solid/chosen/model.json
      And no other branch exists

      Examples:
        | target | branch     |
        | 12     | build/pr-12 |
        | main   | build/main |

    Scenario: New output replaces old output
      Given the branch build/pr-12 with the file old.html
      And the output of 12 with the example plate
      When the output is written
      Then the branch build/pr-12 has the files about.json, index.html, solid/chosen/model.json

  @OUT-02
  Rule: The target is a pull request number or main, nothing else

    Scenario Outline: Refuse another target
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
      Given the output of 12 with the example plate
      When the output is written
      Then the page on build/pr-12 shows plate
      And the page on build/pr-12 does not show cube

    Scenario: Keep the problem of an example
      Given the output of 12 with the example plate that failed with "no tool"
      When the output is written
      Then the page on build/pr-12 shows no tool

  @OUT-04
  Rule: Files of a pull request are only read, and links between them are refused

    Scenario: Refuse a symbolic link
      Given a pull request with a link examples/plate.py to another file
      Then the output is refused because "plate.py is a symbolic link"

  @PUB-01
  Rule: Publishing puts all output on gh-pages, with an overview

    Scenario: Publish main and two pull requests
      Given written output of 9, main and 12
      When I publish
      Then the branch gh-pages has the files .nojekyll, index.html, main/index.html, main/solid/chosen/model.json, pr-12/index.html, pr-12/solid/chosen/model.json, pr-9/index.html, pr-9/solid/chosen/model.json
      And the overview lists main, pr-12, pr-9 in that order

    Scenario: Output that is gone disappears from the site
      Given written output of 9, main and 12
      And I publish
      And the branch build/pr-9 is deleted
      When I publish
      Then the overview lists main, pr-12 in that order

    Scenario: Refuse to publish an empty site
      When I publish
      Then the output is refused because "There is no output to publish yet"

  @PUB-02
  Rule: Text from a pull request is shown as text, never run as code

    Scenario: An example title with HTML
      Given the output of 12 with the example <script>
      When the output is written
      And I publish
      Then the page on gh-pages shows &lt;script&gt;
      And the page on gh-pages does not show <script>
