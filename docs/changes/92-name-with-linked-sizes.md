# The name of a component repeats its parameters

**Kind:** a wrong choice in the design of CBF, in both programs, without a message. The shape is right.

**Agreed:** the part is called `Edge coupler`, without the sizes that follow a parameter.

## Smallest example

```python
from cbf import Box, Parameter, component


@component
class Pin:
    height = 20

    def build(self):
        return Box(5, 5, self.height)


height = Parameter(20)
model = Pin(height=height)
```

## Expected and measured

| Model | Name now | Name expected |
| --- | --- | --- |
| the example above | `Pin (height=height)` | `Pin` |
| HUB75 edge coupler | `Edge coupler (size=size, wall=wall, base=base, guide=guide)` | `Edge coupler` |
| `examples/parameter/trays.py` | `Tray (size=size, wall=wall)` | `Tray` |

These are the names in the model tree, which both programs get. SolidCraft puts `:1` behind it, for the first place of the
part. The volume is not wrong: by hand `5*5*20 = 500`, and SolidCraft measures 500.

## Where it is, and why

`_differing` in `src/cbf/frontend/own_component.py`. It writes every size that differs from the class behind the name, so
that `Knob()` and `Knob(bore=12)` are two parts with two names. A size that follows a parameter always counts as
different, and is written as its formula. A model file usually gives the parameter the name of the size, and so you read
`size=size`.

## Which test missed it

COMPONENT-07 only tests numbers. The scenario *A component with a size that is a parameter* says that it checks this
name, but its examples are numbers too.

## Solution

**A size that follows a parameter is not in the name.** You see and change it in the list of parameters. A size that is a
plain number stays: `Knob (bore=12)`.

- **Not chosen: the value**, as in `Edge coupler (size=80)`. The name does not change along. After choosing Small in the
  program it would still say 80.
- **Two different parts can then get one name**, as with `Pin(height=short)` and `Pin(height=long)` in one design. CBF
  refuses that. So only then the formulas stay in the name, as now: `Pin (height=short)` and `Pin (height=long)`.

For existing models only the name in the CAD program changes. No model becomes an error. The text of the models stays the
same.

## Ready when

- Scenarios check the name with one linked size, with a linked size and a number, and with two parts that are linked to
  different parameters.
- The names are read back from both programs, and every example keeps its volume.
- The API definition, `docs/architecture/components.md` and the changelog say it.
