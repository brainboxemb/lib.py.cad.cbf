"""Steps that give CBF a SolidCraft that is already open.

They start their own SolidCraft, because the other scenarios share one of CBF.

---
rules: [OPEN-01, OPEN-02]
"""

from batches import programs
from behave import then
from expect import calculate, check, close

from cbf.backends import SolidCraft
from cbf.errors import BackendError
from cbf.forge import Forge

BOX = ("solid.box", {"length": 10, "width": 10, "height": 10})
WORK = {
    "a box": [BOX],
    "only a sketch": [("sketch.create", {"plane": "XY"})],
    "a box that was undone": [BOX, ("edit.undo", {})],
}


def _has_no_solidcraft(context):
    """Tell whether this run only collects models, or is about another program."""
    return hasattr(context, "jobs") or SolidCraft not in programs(context)


@then("CBF builds a solid of {formula} mm3 in an open SolidCraft")
def build_in_open_design(context, formula):
    if _has_no_solidcraft(context):
        return
    import solidcraft

    with solidcraft.headless() as session:
        with Forge(SolidCraft(session=session)) as forge:
            forge.build(context.model)
        actual = session.measure()["total"]["volume_mm3"]
    expected = calculate(formula)
    check(close(actual, expected), expected, actual, "SolidCraft")


@then("CBF refuses an open SolidCraft design with {work}")
def refuse_open_design(context, work):
    if _has_no_solidcraft(context):
        return
    import solidcraft

    with solidcraft.headless() as session:
        for name, params in WORK[work]:
            session.call_command(id=name, params=params)
        before = session.call_command(id="document.inspect", params={})
        try:
            with Forge(SolidCraft(session=session)) as forge:
                forge.build(context.model)
            actual = "no refusal"
        except BackendError as error:
            actual = str(error)
        after = session.call_command(id="document.inspect", params={})
    check("is not new" in actual, "is not new", actual, "SolidCraft")
    check(after == before, before, after, "SolidCraft")
