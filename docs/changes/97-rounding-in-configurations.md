# A rounding difference is taken for another shape in a configuration

**Kind:** a mistake in CBF, in MitCAD. You get an error for a model that is right.

## Smallest example

```python
from cbf import Anchor, Box, Configuration, Configurations, Parameter

guide = Parameter(6)
room = Box(10, guide + 1 - 2.3, 5, anchor=Anchor.FRONT_BOTTOM).at(y=2.3)
model = Configurations(room, Configuration("Small", guide=4), Configuration("Medium"), active="Medium")
```

## Expected and measured

| Configuration | By hand | SolidCraft 0.77.0 | MitCAD 0.98.0 |
| --- | --- | --- | --- |
| Medium | `10 * 4.7 * 5 = 235` | 235 | refused |
| Small | `10 * 2.7 * 5 = 135` | 135 | refused |

It depends on the numbers. I translated four kinds of models, each with 60 different sizes, without a CAD program:

| Model | Refused for MitCAD |
| --- | --- |
| a box with its front at a fixed place, as above | 13 of 60 |
| the same box, with a hole | 13 of 60 |
| a box minus a smaller box, both from a fixed left side | 35 of 60 |
| a box with its front at a fixed place, rotated by 30 degrees | 60 of 60 |

SolidCraft refused none of them.

## Where it is, and why

The front of the box stays at 2.3. CBF calculates it twice: as a number, and as a formula. In the formula `guide` disappears,
and what is left is the same in every configuration. The number went through `guide`, so it is 2.3 in one configuration and
2.3000000000000003 in another.

`_result` in `src/cbf/ir/linked.py` then returns that number and throws the formula away. `_refuse_other_shape` in
`src/cbf/backends/configurations.py` compares the numbers exactly.

## Which test missed it

The scenarios of CONFIGURATION-03 only check that another shape is refused. None has a place that a parameter falls out of.

## Solution

1. **When a parameter falls out of a formula, CBF takes the number from the formula.** That is the same number in every
   configuration, because the value of the parameter was never in it. Nothing has to be rounded.
2. **One place for "are these two numbers the same".** The limit of `1e-9` is now written in seven files, each with its own name
   and comparison. They get one function, in `src/cbf/ir/`. The larger margins stay where they are: those of `1e-4` and
   `1e-6` are about how exactly a CAD program measures, or about what is too short to draw.

**Not chosen**

- *Only round before comparing.* It also accepts all the models above. But the numbers then still differ, and every new
  comparison must remember to round. Two numbers that are almost equal can also round to different sides.
- *Round every number that CBF sends.* It changes the sizes of the author, and is not needed.

For existing models: some that MitCAD refused now build. A number can change in its last digit. No model becomes an error.
A model with `cadmath.value` of a parameter that a configuration changes is still refused.

## Ready when

- A scenario builds the example in both programs, and measures 235 and 135.
- A scenario does the same for the box that is rotated.
- A unit test checks that a number without a parameter is exactly the same for different values of that parameter.
- `1e-9` is written in one place in `src/`.
- All other scenarios with measurements still pass.
