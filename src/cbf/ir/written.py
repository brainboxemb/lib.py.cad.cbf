"""Write a formula as text, for a CAD program or for a message.

---
architecture: [ARCH-PARAMETER-01]
rules: [PARAMETER-01]
complexity: medium
reason: A term has numbers, units and names above and below the line.
"""

import math
from fractions import Fraction

from cbf.ir.formulas import (
    AUTHOR,
    DEGREE,
    MILLIMETER,
    Factor,
    Formula,
    Function,
    Named,
    Term,
    Unit,
)

_LARGEST_DIVISOR = 1000
"""A size divided by more than this is written as a decimal number."""


def write(
    formula: Formula, length: str = "", degree: str = "", separator: str = ", "
) -> str:
    """Write a formula as text. Without names for the units it is as in Python.

    Both programs read this notation. Only what stands between the inputs of a function
    differs.
    """
    units = {AUTHOR: length, MILLIMETER: length and "mm", DEGREE: degree}
    text = ""
    for term, times in formula.terms:
        one = _write_term(term, abs(times), units, separator)
        if text:
            text += f" {'-' if times < 0 else '+'} {one}"
        else:
            text = f"-{one}" if times < 0 else one
    return text or "0"


def _write_term(
    term: Term, times: float, units: dict[Unit, str], separator: str
) -> str:
    has_factors = any(not isinstance(one, Unit) for one, _ in term)
    above, below = _fraction(times, has_factors)
    over, under = [], []
    order = sorted(term, key=lambda pair: _order(pair[0]))
    for factor, power in order:
        if isinstance(factor, Unit):
            name = units[factor]
            if name and power > 0 and abs(power) > 1:
                above += f" {name}^{power}"
            elif name and power > 0:
                above += f" {name}"
            elif name:
                # Divided by 20 and by 1 mm is divided by 20 mm.
                below += f" {name}" + (f"^{-power}" if power < -1 else "")
            continue
        written = _write_factor(factor, units, separator)
        (over if power > 0 else under).extend([written] * abs(power))
    if above != "1" or not over:
        over.insert(0, above)
    if below != "1":
        under.append(below)
    # Without brackets, a program can read 20 mm as 20 and then a unit.
    return " * ".join(over) + "".join(
        f" / ({one})" if " " in one else f" / {one}" for one in under
    )


def _write_factor(factor: Factor, units: dict[Unit, str], separator: str) -> str:
    names = (units[AUTHOR], units[DEGREE], separator)
    if isinstance(factor, Named):
        return factor.name
    if isinstance(factor, Function):
        inputs = separator.join(write(one, *names) for one in factor.inputs)
        return f"{factor.name}({inputs})"
    return write(factor.formula, *names)


def _fraction(times: float, has_factors: bool) -> tuple[str, str]:
    """Write a number as something short, such as 1 and 3 for size / 3."""
    text = _digits(times)
    if len(text) <= 5 and not (has_factors and _is_one_part(times)):
        return text, "1"
    near = Fraction(times).limit_denominator(_LARGEST_DIVISOR)
    if near and math.isclose(near, times, rel_tol=1e-12):
        return str(near.numerator), str(near.denominator)
    return text, "1"


def _is_one_part(times: float) -> bool:
    """Tell whether it is a half, a third and so on."""
    return 0 < times < 1 and math.isclose(1 / times, round(1 / times), rel_tol=1e-12)


def _digits(number: float) -> str:
    rounded = round(number, 12)
    return str(int(rounded)) if float(rounded).is_integer() else f"{rounded:.12g}"


def _order(factor: Factor) -> tuple[int, int]:
    """Write units first, then parameters in the order in which they were made."""
    if isinstance(factor, Unit):
        return (0, 0)
    return (1, factor.number) if isinstance(factor, Named) else (2, 0)
