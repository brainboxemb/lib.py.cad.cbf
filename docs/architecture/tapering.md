---
id: ARCH-TAPER-01
title: draft tilts faces, and loft goes from one sketch to another
status: accepted
proven_by:
  - PROBE-DRAFT-01
  - PROBE-DRAFT-02
  - PROBE-LOFT-01
  - PROBE-LOFT-02
  - PROBE-WEDGE-01
  - DRAFT-01
  - DRAFT-02
  - DRAFT-03
  - DRAFT-04
  - LOFT-01
  - LOFT-02
  - LOFT-03
  - LOFT-04
  - TAPER-01
  - TAPER-02
---

# draft tilts faces, and loft goes from one sketch to another

**Problem.** Many parts get narrower to one side: a case that has to leave its mold, a slide that fits
without play, a duct from one size to another. With boxes and cylinders you cannot make those.

**Choice.** There are three ways, and each fits another question.

| You know | You write |
| --- | --- |
| the angle | `case.draft(3, this.side, fixed=this.bottom)` |
| the size at both ends | `TaperedBox(60, 40, 20, top_length=40, top_width=20)` |
| a drawing at both ends | `foot.loft(tip)` |

The CAD program makes the solid each time, with a command of its own.

## draft

`draft` is a method of a solid, because it changes faces that are there already.

- **A positive angle takes material away**, further from the fixed face. An outer wall leans in and a
  hole gets wider, so a part leaves its mold to the side that you look from. A negative angle adds
  material.
- **`fixed` is the face that keeps its size.** There is no default, because the bottom is not always
  the right one. For a boss on a plate it is the top of the plate.
- CBF does not calculate which way the faces are. It asks the program where their edges are, just
  before the draft. Faces on both sides of the fixed face are refused, because the one half would lean
  in and the other half out.
- The faces keep their names. So `case.side` is still the side, and you can round the rim after it.

**Round the upright edges first, and the rim last.** The round corners between the sides belong to the
side, so they tilt along. But a rounded rim runs on smoothly into a side, and does not tilt. SolidCraft makes
that, and MitCAD loses the rounding without an error, or refuses it. So CBF refuses it in both, and
says which order works. CBF does not calculate this: both programs tell which edges are smooth.

**A tilted face has no known place.** CBF would have to calculate where it is now, and only the program
knows that. So you cannot draw or drill on it. Faces that did not tilt keep their place.

## loft

```python
with Sketch(Plane.XY) as foot:
    Rectangle(60, 40)
with Sketch(Plane.XY.offset(30)) as tip:
    Rectangle(30, 20)

model = foot.loft(tip)
```

- `loft` is a method of the first sketch, like `extrude`. That sketch gives the `bottom`, the other
  one the `top`, and all walls together are the `side`. `face("rim")` is the wall of a segment with
  that name on the first sketch.
- **Two sketches.** Between more than two, the programs make another solid from the same drawings:
  15711 and 13660 mm3 for three circles. Two lofts on top of each other are equal in both.
- **One shape on each.** With two shapes it is not clear which one goes to which. A hole is a second
  loft that you cut away.
- **Parallel planes.** Crossing planes gave wrong solids in both programs. The second plane may face
  the other way.

**Difference that stays.** Between two rectangles or two circles both programs make the solid that you
can calculate. From a square to a circle each finds its own way, and the volumes differ by 0.13%.
For a fit, use two shapes of one kind.

## TaperedBox

A tapered box is a basic shape, because its five sizes say all there is to know. SolidCraft has a wedge
for it. MitCAD has no such command, so there CBF draws two rectangles and makes a loft. You see that
in the design, and the volume is equal.

It has the faces of a `Box`. The top and the bottom are flat to the axes, so you can draw and drill
there.

**Considered.**

- One function with an angle or a size. The two do not mix well: an angle needs a fixed face, and a
  size needs none.
- `scale` on an extrude, as in OpenSCAD. MitCAD has no such command, and a wall of 2 mm gets another
  thickness at the top.
- A straight part in `TaperedBox`, as in CBPF. A `Box` under it says the same.

## Later

- A loft to a point, and one along more than two sketches ([#71](https://github.com/brainboxemb/lib.py.cad.cbf/issues/71)).
- A fixed plane halfway the faces, such as the line where two halves of a mold meet
  ([#70](https://github.com/brainboxemb/lib.py.cad.cbf/issues/70)).
