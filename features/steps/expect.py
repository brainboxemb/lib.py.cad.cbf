"""Shared by the steps: compare, and say what was expected.

---
rules: [BUILD-01]
"""

import math


def check(correct, expected, actual, where=""):
    prefix = f"{where}: " if where else ""
    assert correct, f"{prefix}expected {expected}, got {actual}"


def calculate(formula):
    return eval(
        formula,
        {"__builtins__": {}},
        {"pi": math.pi, "asin": math.asin, "tan": math.tan},
    )  # noqa: S307


def close(actual, expected):
    return math.isclose(actual, expected, rel_tol=1e-9, abs_tol=1e-6)
