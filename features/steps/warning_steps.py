"""Steps that look at the warnings of a build.

---
rules: [BUILD-03]
architecture: [ARCH-PIECES-01]
"""

from pathlib import Path

from batches import results
from behave import then
from expect import check


def _check_pieces(context, count, names):
    """Count the pieces in the warnings; no warning counts as 0 pieces."""
    context.warnings = []
    for name, result in results(context).items():
        if name not in names:
            continue
        actual = [str(item.message) for item in result.warnings]
        text = f"This solid fell apart into {count} separate pieces."
        expected = [text] if count else []
        check(actual == expected, expected, actual, name)
        context.warnings.extend(result.warnings)


@then("every backend warns about {count:d} pieces")
def warn_everywhere(context, count):
    _check_pieces(context, count, {"SolidCraft", "MitCad"})


@then("SolidCraft warns about {count:d} pieces")
def warn_in_solidcraft(context, count):
    _check_pieces(context, count, {"SolidCraft"})


@then("MitCAD warns about {count:d} pieces")
def warn_in_mitcad(context, count):
    _check_pieces(context, count, {"MitCad"})


@then("the warning names line {line:d} of {file}")
def warning_line(context, line, file):
    for item in context.warnings:
        actual = (Path(item.filename).name, item.lineno)
        check(actual == (file, line), (file, line), actual)
