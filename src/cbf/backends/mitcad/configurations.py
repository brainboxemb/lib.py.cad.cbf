"""Give a MitCAD design its configurations.

---
architecture: [ARCH-CONFIGURATION-01]
probes: [PROBE-CONFIGURATION-02]
"""

from cbf.backends.base import Command
from cbf.backends.configurations import Table


def configure(table: Table) -> list[Command]:
    """Make the table. MitCAD calls it closed when a row can set every parameter.

    The user can still change a parameter by hand.
    """
    rows = [{"name": name, "values": values} for name, values in table.rows.items()]
    made = {
        "closed": True,
        "parameters": list(table.columns),
        "default": table.active,
        "rows": rows,
    }
    return [
        Command("set_configurations", {"configurations": made}, source=table.source)
    ]
