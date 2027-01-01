# Architecture of CBF

This page shows the whole. Every choice has its own page in [architecture/](architecture/),
with the problem, the choice and the proof.

## What CBF is

CBF describes a CAD model in Python and builds it in a CAD program. The same model works in
SolidCraft and in MitCAD.

- CBF is no CAD program. It knows what the author wants and where it is, and calculates
  only places. The CAD program makes, combines, measures, draws and saves the solid, and
  tells what became of its faces and edges.
- A model says what the shape is, not which commands a program needs for it.
- When the programs differ, CBF gives the same result or a clear error. It does not guess.

## The way of one model

```python
model = Box(60, 40, 10) - Cylinder(d=8, h=20).move(x=15)
```

| Step | Where | What it is then |
| --- | --- | --- |
| 1. Write | `frontend/` | Python objects with operators and methods |
| 2. Describe | `ir/` | a tree: a cut of a box and a moved cylinder |
| 3. Load | `forge/` | that tree, taken from the name `model` in the file |
| 4. Plan | `backends/plan/` | a box at its place, and one cut with a cylinder at its place |
| 5. Translate | `backends/<program>/translate.py` | the commands of one program, as plain data |
| 6. Build | `backends/<program>/builder.py` | a design in the running program |

Steps 1 to 5 need no CAD program, so most mistakes show before one starts. Two things have to
wait until step 6: which edges a fillet changes, and which areas a sketch has in MitCAD.
Only the program knows that, at that moment.

## What each layer knows

```text
forge ──► frontend ──► ir
forge ──► backends ──► ir
```

An arrow means "uses". The frontend and the backends do not know each other; they only
share the tree.

| Layer | Knows | Does not know |
| --- | --- | --- |
| `frontend/` | what a model author writes, and the tree | backends, CAD programs |
| `ir/` | sizes and structure | every other layer |
| `backends/`, the shared part | the tree, places, and faces as a shape and a side | the frontend, and the names and commands of a program |
| `backends/<program>/` | one CAD program: its commands, how to ask it something, and the link between our faces and its names | the frontend and the other program |
| `forge/` | model files, the solid in them, and what every backend can do | which program it is |

`tests/structure/test_layers.py` checks these limits in the imports, and checks that no name
or command of a program is in the shared code.

[The detailed design](design/README.md) says for each function what the CAD programs do
themselves, what CBF chose, and which probe shows it.

## The topics

**Writing a model**

- [Model file](architecture/model.md): a model file holds only the model; `Forge` builds it.
- [Importing](architecture/importing.md): a model file imports another one by its name.
- [API](architecture/api.md): every public function is defined in YAML, and the code must
  match it.
- [Origin](architecture/origin.md): where a new shape is, and which way it points.
- [Copying](architecture/copying.md): `at`, `move` and `rotate` place a shape; `copy`
  gives a second one.
- [Parameters](architecture/parameters.md): a size with a name stays a formula, so you can change it in the
  CAD program.
- [Configurations](architecture/configurations.md): one model in several sizes, from which you choose in the
  CAD program.
- [Own shapes](architecture/own-shapes.md): a class with sizes and `build()` is a solid like
  any other, with faces of its own.
- [Components](architecture/components.md): a component is a part with a name, made in a `with` block
  and placed as often as you like.
- [Materials](architecture/materials.md): a component has a color and a material, and the program
  calculates its mass.
- [Sketches](architecture/sketches.md): a sketch says what is drawn; the CAD program makes
  the solid.
- [Text](architecture/text.md): a text is a 2D shape, with letters that are the same in every
  program.
- [Errors](architecture/errors.md): a mistake is refused as early as possible, with the line
  in the model file.
- [Edges](architecture/edges.md): an edge is chosen by the faces of the shapes that made it.
- [Patterns](architecture/patterns.md): a pattern is a shape and a layout, and the CAD program
  makes the copies.
- [Steps](architecture/steps.md): a hole, a fillet or a chamfer can be defined first, and then has a name.
- [Mirror](architecture/mirror.md): `mirror` gives an image, of a shape or of steps, and the CAD
  program makes it.
- [Holes](architecture/holes.md): `hole` drills in a face, and the CAD program knows that it is
  a hole.
- [Shell](architecture/shell.md): `shell` leaves walls, and a hollow shape has an inside.
- [Tapering](architecture/tapering.md): `draft` tilts faces, and `loft` goes from one sketch to
  another.
- [Dovetail](architecture/dovetail.md): one slide makes the rail and the groove, so they always fit.
- [Compensation](architecture/compensation.md): what the printer needs is apart from the clearance, and
  changes only what you choose.
- [Scaling](architecture/scaling.md): `scale` multiplies sizes from the origin of the solid, and
  the CAD program does it.
- [Cutting through everything](architecture/through.md): such a cut has no size, and the CAD
  program cuts it directly.

**From tree to commands**

- [Model tree](architecture/ir.md): the tree knows sizes and structure, nothing else.
- [Units](architecture/units.md): a model has no unit; the backend says what the numbers
  mean.
- [Planning](architecture/planning.md): a shape is made at its place, without extra moves.
- [Cutting](architecture/cutting.md): everything that is cut from one shape is cut at once.
- [Combining](architecture/combining.md): a joined shape is one body.
- [Backend](architecture/backend.md): a backend first writes all commands, and then runs them
  one by one.

**Solids that fall apart**

- [Loose pieces](architecture/pieces.md): building warns when a solid falls apart.
- [Splitting](architecture/splitting.md): a split gives two sides, and the author chooses one by
  its place.
