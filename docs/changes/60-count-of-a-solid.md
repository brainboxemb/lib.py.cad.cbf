# The number of copies of a solid that is cut away cannot follow a parameter

**Kind:** something that CBF does not have yet, in both programs. It was a choice, and CBPF can do it. You get a clear
error, so no wrong shape.

## Smallest example

```python
from cbf import Box, Cylinder, Linear, Parameter, Type

count = Parameter(3, Type.COUNT)
holes = Cylinder(d=6, h=20).at(x=-40).pattern(Linear(count, x=15))

model = Box(100, 20, 10) - holes
```

For a round hole you can use a sketch. But a hole with a slanted bottom is a solid, such as a revolve, and then
there is no other way. The center coupler has such holes.

## Expected and measured

By hand, the volume is `100*20*10 - count*pi*3**2*10`.

| count | Expected | CBF, both programs | CBPF, SolidCraft 0.77.0 |
| --- | --- | --- | --- |
| 3 | 19151.77 | **refused** | 19151.77 |
| 2 | 19434.51 | **refused** | 19434.51 |
| 6 | 18303.54 | **refused** | 18303.54 |

CBF says: `The number of copies of a solid cannot follow a parameter.`

## Where it is, and why

`refuse_growing` in `src/cbf/backends/plan/layouts.py`, called by `repeat` in `backends/solidcraft/patterns.py` and in
`backends/mitcad/patterns.py`. The choice is DESIGN-PARAMETER-04.

CBF first makes all copies, and then cuts them away in one go. That cut has a list with the name of every copy. When the
count changes in the CAD program, the list stays as it was.

## What CBPF does

It cuts the first one away, and lets SolidCraft repeat that cut. There is no list of names then.

## Which test missed it

None. A scenario checks that CBF refuses it, so this was known. What was missing is a check of the models that already
exist in CBPF against that choice.

## Solution

Do as CBPF, only when the count follows a parameter and the copies are cut away: cut the first one, and repeat the cut. CBF
already does that for a cut through everything (`backends/plan/openings.py`).

- Models with a plain number do not change.
- Copies that are joined (`plate + posts`) and separate copies stay refused.
- A later fillet on the rim of the copies needs their names. That stays refused when the count follows.
- **Not known yet:** whether both programs repeat the cut of every solid, such as a revolve, or one that is made of more
  solids. A probe in both programs comes first. When that shows that it is a large change, I report that before I build it.

## Ready when

- The probe is in `probes/`, with what each program can do.
- This example, and one with a revolve, are scenarios with 3, 6, 2 and 3 copies, measured in both programs.
- What stays refused has a message that tells what to do instead.
