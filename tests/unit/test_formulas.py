"""A calculation with parameters stays a formula, and means the same as in Python.

---
architecture: [ARCH-PARAMETER-01]
rules: [PARAMETER-04, PARAMETER-06]
"""

import pickle

import pytest

from cbf import Box, Parameter, Type, cadmath
from cbf.errors import InvalidModelError
from cbf.frontend.parameters import text_of
from cbf.ir.values import count, number
from cbf.ir.written import write

size = Parameter(80)
wall = Parameter(4)
inner = Parameter(size - 2 * wall)
tilt = Parameter(30, Type.ANGLE)
holes = Parameter(3, Type.COUNT)
same = Parameter(3, Type.COUNT)

CALCULATIONS = [
    (size - 2 * wall, 72, "size - 2 * wall"),
    (size / 2 + 10 - size / 2, 10, "10.0"),
    (100 - size, 20, "100 - size"),
    ((size - 20) / 20, 3, "size / 20 - 1"),
    (size * wall / size, 4, "wall"),
    (10 * holes, 30, "10 * holes"),
    (cadmath.min(6, size / 8), 6, "min(6, size / 8)"),
    (size // 25, 3, "floor(size / 25)"),
    (40 * cadmath.sin(tilt), 20, "40 * sin(tilt)"),
]


@pytest.mark.parametrize(("made", "value", "text"), CALCULATIONS)
def test_a_formula_is_as_short_as_it_can_be(made, value, text):
    """Checks the value of a calculation, and what an author reads in a message.

    ---
    given: a calculation with parameters.
    expect: the value that Python calculates, and the formula without double terms.
    """
    assert cadmath.value(made) == pytest.approx(value)
    assert text_of(made) == text


def test_the_program_reads_the_units_that_an_author_leaves_out():
    """Checks the formula for a program that knows units.

    ---
    given: a length minus a plain number, for a model in inches.
    expect: that the plain number is in inches too.
    """
    formula = number(size - 2, "length").formula
    assert write(formula, "in", "deg") == "size - 2 in"


def test_numbers_in_the_tree_are_real_numbers():
    """Checks that the plan can use a length that follows a parameter as any other.

    ---
    given: a box with a size that follows a parameter.
    expect: that it can be compared, and that a calculation with it has a formula again.
    """
    length = Box(size, 10, 10).node.length
    assert length > 50
    assert write((length / 2).formula) == "size / 2"


def test_two_equal_counts_can_follow_something_else():
    """Checks that CBF does not mistake one parameter for another with the same value.

    ---
    given: two counts of 3, and an ordinary 3.
    expect: that a count is only equal to one with the same formula.
    """
    assert count(holes, "count") == count(holes, "count")
    assert count(holes, "count") != count(same, "count")
    assert count(holes, "count") != 3


def test_functions_work_with_ordinary_numbers():
    """Checks that a class can use cadmath, whatever numbers it gets.

    ---
    given: ordinary numbers.
    expect: ordinary numbers, with a half rounded as in the CAD programs.
    """
    assert cadmath.min(6, 5) == 5
    assert cadmath.sin(30) == pytest.approx(0.5)
    assert [cadmath.round(one) for one in (2.5, -2.5, 2.4)] == [3, -3, 2]


@pytest.mark.parametrize(
    "use", [bool, float, int, round, lambda one: one > 5, lambda one: one == 80]
)
def test_what_loses_the_formula_is_refused(use):
    """Checks that a size never stops following without a message.

    ---
    given: a use of a parameter that gives an ordinary number or an answer.
    expect: an error that names cadmath.value.
    """
    with pytest.raises(InvalidModelError, match=r"cadmath\.value"):
        use(size)


def test_a_model_with_parameters_can_go_to_another_process():
    """Checks that a model is the same after it was packed and unpacked. The checks
    build many models at the same time, in more than one process.

    ---
    given: a box with a size and a place that follow parameters.
    expect: an equal model, with the same formula.
    """
    node = Box(size, inner, 10).at(x=size / 2).node
    again = pickle.loads(pickle.dumps(node))  # noqa: S301
    assert again == node
    assert write(again.child.width.formula) == "inner"


@pytest.mark.parametrize("start", [4, 6, 7.77, 1 / 3, 1234.56])
def test_a_number_without_its_parameter_is_the_same_for_every_value(start):
    """Checks a place that a parameter falls out of. With the value of the parameter the
    last digit would differ, and a configuration would look like another shape.

    ---
    rules: [CONFIGURATION-03]
    given: a front at 2.3, calculated with half a depth that follows a parameter.
    expect: exactly 2.3 without a formula, whatever the value of the parameter is.
    """
    guide = number(Parameter(start), "guide")
    depth = guide + 1 - 2.3

    front = (2.3 + depth / 2) - depth / 2

    assert type(front) is float
    assert front == 2.3
    assert depth - depth == 0
