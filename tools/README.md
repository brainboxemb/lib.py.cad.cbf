# Tools of this repository

This folder has everything that checks, builds and publishes. It is separate from the
library: the library does not import it, and it has its own tests, rules and documents.

| | Library | Tools |
| --- | --- | --- |
| Code | `src/` | `tools/` |
| [Unit, integration and structure tests](docs/testing.md) | `tests/` | `tools/tests/` |
| Rules and scenarios | `features/` | `tools/features/` |
| API definition | `api/` | none |
| Documents | `docs/` | `tools/docs/` |
| Check | `python check.py library` | `python check.py tools` |
| Needs a CAD program | only with `--cad` | never |

The [runner](../runner/docs/batch.md) is a third part, with its own unit tests and
documents: `python check.py runner`. [What belongs where](docs/repository.md) explains the
three parts.

`python check.py` checks all of them. Rules, key points and references work the same way
everywhere; see [how to refer](../CONTRIBUTING.md#refer-to-something).
The parts cannot refer to each other.

## What is here

| Tool | What it does |
| --- | --- |
| `check.py` | runs the checks of one side and prints a short report |
| `options.py` | reads what `check.py` must do |
| `complexity.py` | warns about files and functions that grow too large |
| `trace/` | checks the references and writes an overview |
| `times.py` | reports how long the last check took |
| `probes.py` | runs the probes and compares them with what we noted |
| `gallery/` | builds the examples and makes a page of them |
| `output/` | writes that page to an output branch, and publishes all of them |
| `letters.py` | writes the outlines of the letters that the library gives to MitCAD |
| `cleanup/` | removes branches whose work is done |
| `change.py` | checks that a pull request names an agreed change |

## The key points

- [Three parts](docs/repository.md): the library, the runner and the tools are separate.
- [Checking](docs/check.md): one command checks one side or one part, and says little.
- [Times](docs/times.md): every check keeps its times, and GitHub shows them.
- [Complexity](docs/complexity.md): a file says how complex it may be, and growing beyond that
  gives a warning.
- [Version](docs/version.md): every merge has its own version, and Git counts it.
- [Release](docs/release.md): a new version in the changelog is a release.
- [References](docs/trace.md): they are checked, and the overview comes from the sources.
- [Output](docs/output.md): making and publishing are separate, and only on request.
- [Cleanup](docs/cleanup.md): a branch goes when its pull request is merged, and never when
  that is not certain.
- [Change](docs/change.md): a pull request names an agreed change, or says why it needs none.

[How we test](docs/testing.md) explains the kinds of tests.

## Check the tools

```sh
python check.py tools              # style, tests, rules, references
python check.py tools rule OUT-01  # one rule and its scenarios
```

## What GitHub runs

| Workflow | When | What |
| --- | --- | --- |
| `Library` | every pull request, `main`, or by hand | the checks of the library, and the measurements; a pull request builds only the models that differ |
| `Tools` | every pull request, `main`, or by hand | the checks of the tools and the runner |
| `Change` | every pull request, also when its description changes | checks that it names an agreed change, or gives a reason |
| `Output` | only by hand | builds examples and writes them to `build/pr-X` |
| `Publish` | only by hand | puts all `build/` branches on GitHub Pages |
| `Release` | after `Library` on `main` | makes the tag and the release of a new version in the changelog |
| `Cleanup` | a closed pull request, or by hand | removes finished branches; by hand it only shows them, unless you choose `delete` |

To show the output of a pull request, start `Output` under Actions with the number of
the pull request, and if you like a part of an example name. Then start `Publish`.
[Why these are separate](docs/output.md).

The CAD programs run in the Docker images `cad-solidcraft` and `cad-mitcad`. The
workflows only start commands that also work on your own computer:

```sh
python check.py library examples --cad all
python -m tools.output make 12     # make build/output for pull request 12
python -m tools.output write 12    # pushes to build/pr-12
python -m tools.output publish     # pushes to gh-pages
python -m tools.cleanup brainboxemb/lib.py.cad.cbf   # shows the finished branches
```
