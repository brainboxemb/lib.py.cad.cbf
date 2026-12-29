"""Steps that read along with what CBF says to a CAD program.

---
rules: [MESSAGE-01]
"""

import contextlib

from batches import programs
from behave import then
from expect import check

from cbf.errors import BackendError
from cbf.forge import Forge


@then("every backend passes on what it builds and what it asks")
def pass_on_everything(context):
    for name, messages in _read_along(context).items():
        kinds = {message.builds for message in messages}
        check(kinds == {True, False}, "commands and questions", kinds, name)
        wrong = [one for one in messages if one.error or one.answer is None]
        check(not wrong, "an answer to every message", wrong, name)


@then("the last command that every backend passes on has an error")
def pass_on_refusal(context):
    for name, messages in _read_along(context).items():
        last = [message for message in messages if message.builds][-1]
        check(last.error and last.answer is None, "an error", last, name)


def _read_along(context):
    """Build the model in every program, and return the messages of each."""
    if hasattr(context, "jobs"):  # This run only collects models.
        return {}
    found = {}
    for program in programs(context):
        messages = found[program.__name__] = []
        with (
            contextlib.suppress(BackendError),
            Forge(program(on_message=messages.append)) as forge,
        ):
            forge.build(context.model)
    return found
