"""Shared by the steps: compare, and say what was expected."""


def check(correct, expected, actual, where=""):
    prefix = f"{where}: " if where else ""
    assert correct, f"{prefix}expected {expected}, got {actual}"
