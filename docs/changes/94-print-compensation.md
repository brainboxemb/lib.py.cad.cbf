# A correction for the printer, apart from the clearance

## What it is for

The HUB75 tube clamp slides on a coupler, and both are printed. Two sizes play a part there, and they are not the same:

| | What it is | Belongs to |
| --- | --- | --- |
| clearance | the room that the design needs, so that the parts can slide | the model |
| compensation | what a printer makes a part too thick, or a hole too small | the printer and the material |

`Dovetail` has the first one. For the second one there is nothing, so with another printer you change the clearance. Then
the model no longer says how much room was meant.

## How you write it

`Compensation` says what one side needs. `shrink` and `grow` use it on a size that you choose:

```python
from cbf import Box, Compensation, component, shrink


@component
class Pin:
    diameter = 10

    def build(self):
        return Box(shrink(self.diameter, self.compensation), 6, 4)


PRINT = Compensation(0.1)
PrintedPin = component(Pin, compensation=PRINT)

model = PrintedPin()  # 9.8 wide
```

| You write | You get |
| --- | --- |
| `Compensation(0.1)` | 0.1 mm for each side |
| `Compensation(relative=0.005)` | half a percent of the size, for each side |
| `Compensation(relative=0.005, minimum=0.15, maximum=0.3)` | the same, but at least 0.15 and at most 0.3 |
| `shrink(10, PRINT)` | 9.8: a pin gets smaller at both sides |
| `grow(10, PRINT)` | 10.2: a hole gets larger at both sides |
| `grow(10, PRINT, sides=1)` | 10.1: a depth has one side |

**It is a property of a component**, beside its color and material:

- `@component(color="#b80d0a", material=petg, compensation=PRINT)`, or later with `component(Pin, compensation=PRINT)`, as
  you now give another color. What you do not give stays as it was.
- In `build()` it is `self.compensation`. Without one it is 0, so a model that uses it also works without a printer.
- **Nothing changes by itself.** Only a size with `grow` or `shrink` around it gets another value. A component in it has
  its own compensation, and does not take over that of the outer one.

**A dovetail takes it too**, because its walls are not straight and one size is not enough:

```python
slide = Dovetail(width=15, height=4, clearance=0.2)

clamp = block + slide.rail(16, compensation=self.compensation)      # every wall 0.1 inward
coupler = plate - slide.groove(16, compensation=self.compensation)  # every wall 0.1 outward
```

A relative compensation is a part of the width of the slide. The round corners keep their radius, which gives them a little
more room.

The room in the model is then 0.4, and after printing it should be the 0.2 of `clearance`.

**Refused, with a message**: a minimum above the maximum, a size that is 0 or less after `shrink`, and `sides` other than
1 or 2. A compensation below 0 is allowed, for a printer that makes parts too small.

**Not part of it**

- A correction of the whole shape. The slicer can do that.
- Values for a printer. You measure them with a test piece.
- A list of tolerances such as H7.

## Advice for the author

A page of its own in the guide, `docs/guide/parts-that-fit.md`: when you need clearance and when compensation, how you
find the values, and that the slicer must not correct the same thing, because it then counts double. The explanations of
`Dovetail` and `Compensation` link to it.

## What the programs do

Nothing new. It is a calculation before the size goes to the program. A size that follows a parameter stays a formula,
with the `min` and `max` that `cadmath` already has.

## Different from CBPF

CBPF has `Compensation`, `grow` and `shrink`, and this takes them over
([change 0318](https://github.com/brainboxemb/lib.py.cad.cbpf/blob/main/docs/dhf/changes/0318-parametric-compensation.md)).

| CBPF | Here | Why |
| --- | --- | --- |
| `ComponentProperties(material=..., appearance=..., compensation=...)` | `component(..., material=..., color=..., compensation=...)` | CBF already gives color and material this way |
| `properties = ComponentProperties()` in the class, and `self.properties.compensation` | `self.compensation` | nothing to declare first |
| `Pin.with_compensation(PRINT)` | `component(Pin, compensation=PRINT)` | the same way as another color |
| `faces=2` | `sides=2` | a face is something else in CBF |
| a dovetail is calculated by hand, with a factor for the slope | an argument of `rail` and `groove` | `Dovetail` knows its own walls |

To reuse one set for many parts, you put the values in a dict: `component(Pin, **PRINTED)`.

## What it means for existing models

Nothing, unless a class of your own already has a size called `compensation`. That one keeps working, and then the class
cannot get this property.

## Tests

By hand, and in both programs where it says so:

- `shrink(10, Compensation(0.1))` is 9.8, and `grow` is 10.2, or 10.1 with one side.
- `Compensation(relative=0.005, minimum=0.15)`: 10 grows to 10.3, and 40 to 40.4. The first one meets the minimum.
- In both programs: the size is a parameter that goes from 10 to 40 and back, with the same values.
- In both programs: a rail and a groove with a clearance of 0.2, and a compensation of 0.1 on each. Moved less than 0.4
  they share nothing, and moved further they do.
- A component without compensation has the same volume as before.
- Two parts with the same name and another compensation are refused, as with other differences.
- Every refusal above.

## Ready when

These tests pass in both programs, and the API definition, the guide, the page with advice and an example with
a pin and a hole are there.
