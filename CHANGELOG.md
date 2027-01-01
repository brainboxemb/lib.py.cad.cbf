# Changelog

What you notice when you write models with CBF. The number behind an entry is the pull
request, which has the details. Work on tests, tools and the inside of CBF is not listed.

`python -m cbf --version` shows which CBF you have. `0.2.0.dev3+g1a2b3c4` is a *snapshot*: the third
merge after release 0.1.0, with its commit. [How the version works](tools/docs/version.md).
What is merged after the last release is under *Unreleased*. Read
[Change your model](#change-your-model) before you take a newer CBF.

In each subject the newest entry comes first.
[How to add an entry](CONTRIBUTING.md#write-it-in-the-changelog).

## Unreleased

Nothing yet.

## 0.4.0 - 2027-01-01

Describe a step once, and then add, repeat or mirror it by its name.

### Place and repeat

- `Hole`, `Fillet` and `Chamfer` describe a step before you use it. Add it with `plate + hole + rim`, and repeat it by its
  name: `finished.pattern([hole, rim], Linear(5, x=20))`. `hole.side` is the wall of the hole, to choose its rim with.
  ([#114](https://github.com/brainboxemb/lib.py.cad.cbf/pull/114))
- `mirror` can put steps of a solid on the other side too: `body.mirror([ear, bore], Plane.YZ)`. In the CAD program it is
  a mirror of those steps, so the other side follows when you change them.
  ([#114](https://github.com/brainboxemb/lib.py.cad.cbf/pull/114))
- A `hole` can be repeated as a step, as in `drilled.pattern(drilled, Linear(5, x=20))`.
  ([#114](https://github.com/brainboxemb/lib.py.cad.cbf/pull/114))
- MitCAD no longer refuses the mirror image of a cut with `through_all=True`.
  ([#114](https://github.com/brainboxemb/lib.py.cad.cbf/pull/114))

### Solids

- `plate - a - b` is now a cut for each shape in the CAD program, and no longer loose shapes with one cut for all. They
  stay one cut when a size follows a parameter, and from the cut that splits the solid. The shape of your model stays
  the same.
  ([#114](https://github.com/brainboxemb/lib.py.cad.cbf/pull/114))
- MitCAD no longer stops with `'Grid' object has no attribute 'shape'` when you round the edges of a repeated shape that
  something was cut from.
  ([#114](https://github.com/brainboxemb/lib.py.cad.cbf/pull/114))

## 0.3.2 - 2027-01-01

A repair for large solids in MitCAD 0.100.0.

### Solids

- In MitCAD 0.100.0 you can again round, cut off, hollow out, tilt or drill a solid with more than 40 faces or edges. It
  stopped with `string indices must be integers, not 'str'`.
  ([#109](https://github.com/brainboxemb/lib.py.cad.cbf/pull/109))

## 0.3.1 - 2027-01-01

A repair for models with configurations in MitCAD.

### Parameters

- MitCAD no longer refuses a model with configurations because of a rounding difference, with the message that it is another
  shape. ([#104](https://github.com/brainboxemb/lib.py.cad.cbf/pull/104))

## 0.3.0 - 2026-12-31

Parts that fit when you print them, and patterns that repeat a hole together with its chamfer.

### Change your model

- A fillet or a chamfer on copies of which the number follows a parameter is now an error, because in the CAD program it
  missed the new copies. Repeat it together with its hole, see below.
  ([#61](https://github.com/brainboxemb/lib.py.cad.cbf/pull/61))

### Solids

- `rail` and `groove` of a `Dovetail` take a `compensation`, which moves every wall for what your printer does.
  ([#95](https://github.com/brainboxemb/lib.py.cad.cbf/pull/95))
- `Dovetail` makes a rail and a groove that fit from one description: with round or cut corners, a lip, a neck, a taper, a
  lead and an entry. See [the guide](https://github.com/brainboxemb/lib.py.cad.cbf/blob/v0.3.0/docs/guide/modeling.md#a-rail-and-a-groove-that-fit).
  ([#87](https://github.com/brainboxemb/lib.py.cad.cbf/pull/87))

### Place and repeat

- `pattern` can repeat steps of a solid, such as a hole with its chamfer: `beveled.pattern([hole, beveled], Linear(4, x=25))`.
  First what you repeat, then how.
  ([#61](https://github.com/brainboxemb/lib.py.cad.cbf/pull/61))
- `plate - hole.pattern(...)` is now one hole and a pattern of it in the CAD program, and no loose copies. The number of
  copies can follow a parameter. The shape of your model stays the same.
  ([#61](https://github.com/brainboxemb/lib.py.cad.cbf/pull/61))

### Sketches

- A round corner keeps its place in SolidCraft when its radius follows a parameter. Before, it got a wrong shape without a
  message.
  ([#61](https://github.com/brainboxemb/lib.py.cad.cbf/pull/61))

### Own shapes and components

- `Compensation` says how much your printer makes a side too large, and `grow` and `shrink` correct a size with it. A
  component of your own class can have one, as `self.compensation`. See
  [parts that fit](https://github.com/brainboxemb/lib.py.cad.cbf/blob/v0.3.0/docs/guide/parts-that-fit.md).
  ([#95](https://github.com/brainboxemb/lib.py.cad.cbf/pull/95))
- A component no longer has its linked sizes in its name: `Coupler(size=size)` is `Coupler` in the CAD program, and not
  `Coupler (size=size)`. They are only there when two different parts would get the same name.
  ([#93](https://github.com/brainboxemb/lib.py.cad.cbf/pull/93))
- `Forge().list_files("table.py")` lists the files that a model uses, and which file imports which. It does
  not run the model, so it also works when there is a mistake in it.
  ([#85](https://github.com/brainboxemb/lib.py.cad.cbf/pull/85))
- `@component` works above an ordinary class: `class Knob:` instead of `class Knob(Solid):`. The second one still works.
  ([#56](https://github.com/brainboxemb/lib.py.cad.cbf/pull/56))

### Parameters

- A size of a class can be a parameter: `class Tray: size = Parameter(60)`. Open that file and you can change
  `size` in the CAD program. A file above it links its own parameter: `Tray(size=size)`.
  ([#56](https://github.com/brainboxemb/lib.py.cad.cbf/pull/56))
- `from cbf.helpers import half, midpoint`: `half(size)` gives half of a size, and `midpoint(left, right)`
  the number in the middle. In the CAD program they stay a formula.
  ([#56](https://github.com/brainboxemb/lib.py.cad.cbf/pull/56))

## 0.2.0 - 2026-12-30

A model can have parameters and configurations, which you change in the CAD program.

### Place and repeat

- A `pattern` of `extrude(through_all=True)` is one cut with a pattern in the CAD program, which you
  can edit there. A copy that misses the solid is no longer an error, as in any other pattern.
  ([#52](https://github.com/brainboxemb/lib.py.cad.cbf/pull/52))

### Own shapes and components

- A `proj.yml` beside a model says in which folders it finds the models that it imports, for example
  the catalog. When two folders have a file with the same name, the first folder wins. That was an
  error before, also for `model_path`.
  ([#50](https://github.com/brainboxemb/lib.py.cad.cbf/pull/50))

### Parameters

- `Configurations` gives one model several sizes, each with a name, such as M3, M4 and M5. You choose
  one from the list in the CAD program. Every one must have the same steps.
  ([#54](https://github.com/brainboxemb/lib.py.cad.cbf/pull/54))
- `size = Parameter(80)` gives a size a name in the CAD program. Change it there, and everything
  that you calculated with it follows. `Type` says what the number means, and `cadmath` has
  functions such as `min`, `floor` and `sin` for the calculation.
  ([#49](https://github.com/brainboxemb/lib.py.cad.cbf/pull/49))

## 0.1.0 - 2026-12-30

The first release. *Change your model* is for models that were written for an earlier commit.

### Change your model

These changes can break a model that worked before, or give it another shape.

- **`move` places the shape itself.** It gave a second shape before. For a second one, write
  `hole.copy().move(x=30)` in place of `hole.move(x=30)`. Often there is no error, so look for
  `move` in your models, also in loops: there it goes on from the last place.
  ([#36](https://github.com/brainboxemb/lib.py.cad.cbf/pull/36))
- **`Edges.along` no longer names the shape that you work on.** Write `Edges.along(Axis.Z)` in
  place of `Edges.along(plate, Axis.Z)`. In a combined solid, write
  `Edges.along(Axis.Z, of=plate)`.
  ([#33](https://github.com/brainboxemb/lib.py.cad.cbf/pull/33))
- **A cone that is as wide at the top as at the bottom is refused.** Use `Cylinder`.
  ([#25](https://github.com/brainboxemb/lib.py.cad.cbf/pull/25))
- **A pattern on a sketch can do less.** A pattern of a pattern, a shape made with `-` or `&`,
  and more than 500 copies are refused there. Extrude first, and repeat the solid.
  ([#21](https://github.com/brainboxemb/lib.py.cad.cbf/pull/21))
- **`at` and `rotate` place the shape itself.** They gave a second shape before. Use `copy()`
  when you need both.
  ([#5](https://github.com/brainboxemb/lib.py.cad.cbf/pull/5))

### Solids

- `scale` makes a solid larger or smaller, with one factor or one for each axis. `split` splits
  it with a plane, and you choose a side with `positive` or `negative`.
  ([#47](https://github.com/brainboxemb/lib.py.cad.cbf/pull/47))
- `draft` tilts faces by an angle, and `TaperedBox` is a box with another size at the top.
  ([#45](https://github.com/brainboxemb/lib.py.cad.cbf/pull/45))
- `shell` hollows a solid with walls of one thickness. `this.inside` gives the faces inside.
  ([#38](https://github.com/brainboxemb/lib.py.cad.cbf/pull/38))
- `Sphere`, `Cone` and `Torus`. `a + b` joins, and `a & b` keeps what both have. `anchor=` chooses
  which point of a basic shape is at the origin.
  ([#2](https://github.com/brainboxemb/lib.py.cad.cbf/pull/2))
- `Box`, `Cylinder` and `a - b`.
  ([#1](https://github.com/brainboxemb/lib.py.cad.cbf/pull/1))

### Holes

- `Thread("M6")` in place of a diameter makes a tapped hole. With `modeled=True` the groove is
  drawn too.
  ([#32](https://github.com/brainboxemb/lib.py.cad.cbf/pull/32))
- `bottom=DrillPoint()` ends a hole in the point of a drill, with the angle that you choose.
  ([#31](https://github.com/brainboxemb/lib.py.cad.cbf/pull/31))
- `hole` drills one or more holes in a flat face, also with a `Countersink` or a `Counterbore`.
  ([#29](https://github.com/brainboxemb/lib.py.cad.cbf/pull/29))

### Sketches

- `Text` writes a line of text, to raise or engrave. Without `font` it looks the same in both
  programs.
  ([#46](https://github.com/brainboxemb/lib.py.cad.cbf/pull/46))
- `foot.loft(tip)` makes a solid from one sketch to another.
  ([#45](https://github.com/brainboxemb/lib.py.cad.cbf/pull/45))
- `extrude(through_all=True)` cuts through everything, without a size.
  ([#30](https://github.com/brainboxemb/lib.py.cad.cbf/pull/30))
- `Slot`, `Ellipse`, `RegularPolygon`, and `Rectangle` with a `radius`.
  ([#28](https://github.com/brainboxemb/lib.py.cad.cbf/pull/28))
- `Outline` draws a free shape of lines and arcs. A segment can have a name, to ask for its face
  later. `revolve` turns a sketch around an axis.
  ([#6](https://github.com/brainboxemb/lib.py.cad.cbf/pull/6))
- `Sketch` on a plane or a flat face, with `Rectangle`, `Circle` and `extrude`.
  ([#5](https://github.com/brainboxemb/lib.py.cad.cbf/pull/5))

### Edges and faces

- `this` is the shape before the dot: `plate.hole(this.top, d=5)`. `plate.top` keeps working.
  ([#37](https://github.com/brainboxemb/lib.py.cad.cbf/pull/37))
- A fillet that makes a solid larger in MitCAD is refused, because that solid is wrong. Not every
  wrong solid is found; a smaller radius helps.
  ([#19](https://github.com/brainboxemb/lib.py.cad.cbf/pull/19))
- Edges can be chosen on a solid with many holes in SolidCraft. That failed before.
  ([#17](https://github.com/brainboxemb/lib.py.cad.cbf/pull/17))
- An edge that is already smooth is skipped. You get an error only when all chosen edges are.
  ([#6](https://github.com/brainboxemb/lib.py.cad.cbf/pull/6))
- `fillet` and `chamfer`, with edges chosen by the faces beside them: `Edges.between`,
  `Edges.around` and `Edges.along`.
  ([#4](https://github.com/brainboxemb/lib.py.cad.cbf/pull/4))

### Place and repeat

- `mirror` gives the mirror image of a solid or a 2D shape.
  ([#27](https://github.com/brainboxemb/lib.py.cad.cbf/pull/27))
- `skip` leaves out places of a pattern of solids. `Linear(y=50, within=230)` makes as many copies
  as fit.
  ([#21](https://github.com/brainboxemb/lib.py.cad.cbf/pull/21))
- `pattern` works for 2D shapes on a sketch too.
  ([#18](https://github.com/brainboxemb/lib.py.cad.cbf/pull/18))
- `pattern` repeats a solid with `Linear`, `Rectangular` or `Circular`.
  ([#17](https://github.com/brainboxemb/lib.py.cad.cbf/pull/17))
- `at`, `move` and `rotate`.
  ([#1](https://github.com/brainboxemb/lib.py.cad.cbf/pull/1))

### Own shapes and components

- A component can have a `color` and a `material`. `Materials` has twelve common ones, and
  `measure` gives the mass.
  ([#44](https://github.com/brainboxemb/lib.py.cad.cbf/pull/44))
- `@component` above a class of your own makes every use of it a component.
  ([#43](https://github.com/brainboxemb/lib.py.cad.cbf/pull/43))
- `Component` makes a design of more parts, each with a name. A copy is the same part at another
  place.
  ([#42](https://github.com/brainboxemb/lib.py.cad.cbf/pull/42))
- A model file can import a shape from another model file. `model_path` says where your models
  are.
  ([#40](https://github.com/brainboxemb/lib.py.cad.cbf/pull/40))
- A class that extends `Solid` is a shape with your own sizes.
  ([#39](https://github.com/brainboxemb/lib.py.cad.cbf/pull/39))

### Build, measure and save

- Every merge has its own version, and `python -m cbf --version` shows it.
  ([#51](https://github.com/brainboxemb/lib.py.cad.cbf/pull/51))
- CBF is tested with SolidCraft 0.77.0 and MitCAD 0.98.0.
  ([#35](https://github.com/brainboxemb/lib.py.cad.cbf/pull/35),
  [#16](https://github.com/brainboxemb/lib.py.cad.cbf/pull/16))
- When a CAD program refuses something, the error names the line in your model.
  ([#15](https://github.com/brainboxemb/lib.py.cad.cbf/pull/15))
- `on_message` lets a program read along with what CBF sends to the CAD program.
  ([#23](https://github.com/brainboxemb/lib.py.cad.cbf/pull/23))
- `session` builds in a SolidCraft or MitCAD that is already open.
  ([#12](https://github.com/brainboxemb/lib.py.cad.cbf/pull/12),
  [#14](https://github.com/brainboxemb/lib.py.cad.cbf/pull/14))
- `units` says what the numbers in a model mean: `mm`, `cm`, `m`, `in` or `ft`.
  ([#13](https://github.com/brainboxemb/lib.py.cad.cbf/pull/13))
- `save` writes the design or a STEP file. You get a warning when a solid falls apart into loose
  pieces.
  ([#3](https://github.com/brainboxemb/lib.py.cad.cbf/pull/3))
- `Forge` and `python -m cbf` build a model file in SolidCraft or MitCAD.
  ([#1](https://github.com/brainboxemb/lib.py.cad.cbf/pull/1))
