"""A model file runs once for every configuration, with the values of that one.

---
architecture: [ARCH-CONFIGURATION-01]
rules: [CONFIGURATION-03]
"""

from pathlib import Path

import pytest

from cbf.backends import SolidCraft
from cbf.errors import InvalidModelError
from cbf.forge.loader import load

PAIR = """
from cbf import Box, Configuration, Configurations, Parameter
def size(value): return Parameter(value)
long, wide = size(80), size(40)
model = Configurations(Box(long, wide, 10), Configuration("A", wide=50))
"""

HIDDEN = """
from cbf import Box, Configuration, Configurations, Parameter, cadmath
inner = Parameter(50)
if cadmath.value(inner) == 50:
    size = Parameter(80)
    inner = Parameter(size - 10)
model = Configurations(Box(inner, 10, 10), Configuration("A", inner=30))
"""

FORMULA = """
from cbf import Box, Configuration, Configurations, Parameter
size = Parameter(80)
inner = Parameter(size - 10)
model = Configurations(
    Box(inner, 10, 10), Configuration("A", inner=30), Configuration("B")
)
"""


def _load(text):
    return load(Path("model.py"), read=lambda path: text.encode())


def test_two_parameters_of_one_line_get_their_own_values():
    """Checks parameters that one function makes. A parameter has no name when it is
    made, and here the line is the same for both.

    ---
    given: a file in which one line makes long and wide, and a configuration for wide.
    expect: only wide has the value of the configuration.
    """
    (row,) = _load(PAIR).rows

    assert [float(row.child.length), float(row.child.width)] == [80, 50]


def test_a_parameter_that_is_made_twice_gets_the_right_value():
    """Checks a name that is used again, so that the first parameter has no name.

    ---
    given: a file that makes inner once more, from another parameter.
    expect: the second one, which the name stands for, has the value.
    """
    (row,) = _load(HIDDEN).rows

    assert float(row.child.length) == 30


def test_a_parameter_that_does_not_get_its_value_is_an_error():
    """Checks a file that makes other parameters when it runs again.

    ---
    given: a file that makes size on another line in every run.
    expect: an error that names the configuration and the parameter.
    """
    text = """
import sys
from cbf import Box, Configuration, Configurations, Parameter
sys.cbf_runs = getattr(sys, "cbf_runs", 0) + 1
if sys.cbf_runs == 1:
    size = Parameter(80)
else:
    size = Parameter(80)
model = Configurations(Box(size, 10, 10), Configuration("A", size=60))
"""

    with pytest.raises(InvalidModelError, match="configuration 'A': size does not get"):
        _load(text)


def test_the_design_has_every_parameter_that_a_configuration_needs():
    """Checks a configuration that gives a number to what is a calculation in another.
    In the active one nothing follows size, but B still needs it.

    ---
    given: inner is 30 in A, which is active, and size - 10 in B.
    expect: the design has both parameters, and the table has the formula for B.
    """
    commands = SolidCraft().translate(_load(FORMULA))

    made = {
        one.params["name"]: one.params["expression"]
        for one in commands
        if one.name == "parameters.add"
    }
    rows = [one.params["values"] for one in commands if one.name == "config.row"]
    assert made == {"size": "80 mm", "inner": "30 mm"}
    assert rows == [{"inner": "30 mm"}, {"inner": "size - 10 mm"}]
