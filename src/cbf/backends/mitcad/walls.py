"""Refuse a fillet or a chamfer that breaks through a wall, because MitCAD does not.

---
architecture: [ARCH-SHELL-01]
"""

from cbf.backends.base import Command
from cbf.backends.mitcad.design import Design
from cbf.backends.mitcad.names import is_behind_wall, is_from_outside
from cbf.errors import BackendError

_MARGIN = 1e-4


def refuse_broken_wall(design: Design, command: Command) -> None:
    """Measure whether a new face on the outside reaches the hollow inside.

    The wall is then gone at that place, but MitCAD makes a solid that crosses itself
    and gives no error. A face beside an opening may touch the inside.

    ---
    rules: [SHELL-04]
    probes: [PROBE-SHELL-04]
    """
    uid, body = command.params["uid"], command.params["def"]["body"]
    faces = [face["names"][0] for face in design.query("faces", body=body)]
    behind = [name for name in faces if is_behind_wall(name)]
    if not behind:
        return
    for new in (name for name in faces if is_from_outside(name, uid)):
        for inside in behind:
            first, second = {"body": body, "face": new}, {"body": body, "face": inside}
            answer = design.query("measure", a=first, b=second)
            if answer["between"]["distance"] < _MARGIN:
                raise BackendError(
                    f"{command.place}This {command.finish.operation} breaks through "
                    "the wall of a hollow solid. Make it smaller, or do it before "
                    "shell."
                )
