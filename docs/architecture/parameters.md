---
id: ARCH-PARAMETER-01
title: A parameter is a number that remembers its formula
status: accepted
proven_by:
  - PROBE-PARAMETER-01
  - PROBE-PARAMETER-02
  - PARAMETER-01
  - PARAMETER-02
  - PARAMETER-03
  - PARAMETER-04
  - PARAMETER-05
  - PARAMETER-06
  - PARAMETER-07
  - PARAMETER-08
  - tests/unit/test_formulas.py
---

# A parameter is a number that remembers its formula

**Problem.** Python calculates `size - 2 * wall` before a CAD program sees it. The design then has the
right size, but nobody can change `size` there: the calculation is gone.

**Choice.** `Parameter` gives a number that remembers how it was calculated. CBF sends that calculation to
the program, in the same words.

```python
size = Parameter(80)
wall = Parameter(4)
inner = Parameter(size - 2 * wall)
holes = Parameter(cadmath.floor((size - 20) / 20) + 1)
```

In both programs you find `size`, `wall`, `inner` and `holes` with these formulas. Change `size` there, and
the design follows.

## What an author has to know

- **Only what you call a Parameter is one.** An ordinary number stays a number.
- **Its name is the name of the variable**, at the top of the model file or of a class. So you write it once.
- **It has a type.** Without one it is a length. A number of holes is `Parameter(4, Type.COUNT)`, because
  4 mm holes do not exist. When you forget it, the message tells what to write. For a calculation CBF knows the
  type itself: a length divided by a length is a ratio.
- **Only the file that you build gives parameters.** In a file that you import, a `Parameter` is an ordinary
  number. So a part from another file does not fill your design. Link the sizes that you want to
  change: `Knob(diameter=size)`.
- **A size of a class can be a parameter**, see below.
- **A size never stops following without a message.** `if size > 50:` or `math.sqrt(size)` would use the number of
  this moment, and nobody would notice. Both are refused. `cadmath` has the functions that both programs know, and
  `cadmath.value(size)` gives the number when that is what you want.
- **An unused parameter is not in the design**, because it would do nothing there.

## A part with its own parameters

The sizes of a part are in its class. Write `Parameter` there, and you can open the file of the part and
change it in the CAD program:

```python
# tray.py
@component
class Tray:
    size = Parameter(60)
    wall = Parameter(3)
```

A file above it makes its own parameters, and links them with the argument:

```python
# trays.py
size = Parameter(60)
model = Tray(size=size)
```

There `size` changes the tray, and `wall` is an ordinary 3. The names need not be the same.

- **A parameter in a class is a number, not a calculation.** With `half = Parameter(size / 2)`, `Tray(size=80)` would
  still have the half of 60. Make the calculation in `build()`, with `self.size`.
- **Two parameters in one design cannot have the same name.** Two classes in one file can both have a `size`. CBF
  refuses that when the design uses both, because the program has one list.

## How it works

**In the frontend**, a calculation gives an `Expression`: the value of this moment and a formula. It is no
real number for Python, so everything that would lose the formula is an error.

**In the tree**, it becomes a `Linked`. That is a real number, so the plan can compare and calculate with it as
before, and what is calculated with it has a formula again. A node does not know about parameters: its numbers
come through `ir/values.py`, which also checks the type.

**A formula** (`ir/formulas.py`) is a sum of terms, with what it means: a length, an angle or neither. So
`size / 2 + 10 - size / 2` is only 10, and CBF adds the unit that an author leaves out: the 2 in `size - 2`
is a length. When no parameter is left, CBF takes the number from the formula, and not the one that was calculated with the
value of the parameter. So it is exactly the same for every value, without rounding.

**In a backend**, `backends/parameters.py` writes the formulas as text, and first makes the parameters. It
is the last step before the commands are ready, so the shape functions need not know it.

## Where a program takes only numbers

A program does not take a formula everywhere. Then CBF gets the same result in another way:

| What follows | SolidCraft | MitCAD |
| --- | --- | --- |
| a turned solid that moves | a second move | a construction plane at a distance |
| a point on a sketch | a formula, and a hold on every point that stays | dimensions from the origin of the sketch |
| the middle point of an arc | a point that the arc goes through | the same |
| the place of a component | a second move | the same |
| the point about which something is scaled | a move afterwards | the same |
| more copies on a sketch | the pattern on the sketch | a pattern of the cut |
| more copies of a solid that is cut away or joined | a pattern of that step | the same |

**Refused, with a clear message**: the angles of `rotate`, a factor for one axis, the direction of a row, the
number of loose copies of a solid, and the number of sides of a polygon. A program has no formula for these, or names
the copies one by one.

**What a program does later.** When a change takes away an edge that a fillet uses, the program itself tells
that. CBF is not there any more. Building the model file with the new value can still work, because CBF then
chooses the edge again.

In MitCAD a join in a model with parameters makes one body at once, because the number of loose pieces can
change. CBF cannot count those pieces, so there you get no warning about them
([ARCH-PIECES-01](pieces.md)).

## Different from CBPF

There every number at the top of a file with a name in lower case became a parameter, and a name such as
`length_mm` gave the unit. That is less to write, but a number could become a parameter by accident, and a
comparison silently used the number of the moment.

**Not chosen**

- *`Type.LENGTH` always in the model.* Most sizes are lengths.
- *Finding out from its use that a number is a count.* The same parameter can be used twice, and
  then the mistake shows far from the place where it was made.
- *Linking by name*, so that a `size` above goes to every part with a `size`. With two parts that each have
  their own `wall` that goes wrong, and a typing mistake would leave a size behind without a message.
- *Parameters of an imported part in the design above it.* The author of the design decides what can be changed
  in it, and not the author of a part.
