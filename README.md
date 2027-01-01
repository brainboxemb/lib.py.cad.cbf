# CBF

Describe CAD models in Python and build them in SolidCraft or MitCAD.

```python
from cbf import Box, Cylinder

model = Box(60, 40, 10) - Cylinder(d=8, h=20)
```

CBF is a new start of [CBPF](https://github.com/brainboxemb/lib.py.cad.cbpf), with
the same way of writing models and a small core. It is in an early stage: five
basic shapes, joins, cuts, intersections, fillets, chamfers, patterns, positions and rotations.

- [Modeling guide](docs/guide/modeling.md): how to write a model
- [Parts that fit](docs/guide/parts-that-fit.md): how much room to give, and what to correct for a 3D printer
- [What CBF cannot do](docs/guide/limits.md): the known limits, and what you can do now
- [API](api/README.md): every function on one page, with a link to its definition
- [Changelog](CHANGELOG.md): what is new, and what to change in your models
- [Architecture](docs/architecture.md): the whole, with a page for every key point

To develop CBF itself:

- [How to develop CBF](CONTRIBUTING.md): set up, test and refer
- [Changes](docs/changes/README.md): what we agreed to change, and why
- [How we test](tools/docs/testing.md): the kinds of tests and what goes where
- [Runner](runner/docs/batch.md): builds many models in one session, for the tests
- [Tools of this repository](tools/README.md): checks, output and GitHub

```text
src/cbf/
  frontend/       what the model author writes
  ir/             small immutable nodes
  backends/       planner, and a translator and connection per CAD program
  forge/          loads a model file and builds it with a backend
examples/         model files, by category
api/              definition of every public function (YAML)
features/         rules and scenarios (behave), in the same folders as api/
tests/            unit, integration and structure tests (pytest)
probes/           how the CAD programs behave
runner/           builds many models in one session, for tests and examples
tools/            checks and publishes; separate from the library, with its own tests
```

[License](LICENSE.md): MIT, except the models in `examples/complete/`, which are
CC BY-NC-SA 4.0, and the outlines of the letters, which have the license of their font.
