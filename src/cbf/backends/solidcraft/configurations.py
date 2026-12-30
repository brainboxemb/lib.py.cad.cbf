"""Give a SolidCraft design its configurations.

---
architecture: [ARCH-CONFIGURATION-01]
probes: [PROBE-CONFIGURATION-01]
"""

from cbf.backends.base import Command
from cbf.backends.configurations import Table

_FIRST = "Default"
"""SolidCraft makes this one itself, with the values that the design has."""


def configure(table: Table) -> list[Command]:
    """Make the table, with the configurations in the order of the author.

    The active one is the row that SolidCraft makes itself, because the design already
    has its values. So nothing has to be calculated again.
    """
    names = list(table.rows)
    first = {"name": _FIRST, "rename": table.active, "values": table.rows[table.active]}
    rows = [first] + [
        {"name": name, "values": values}
        for name, values in table.rows.items()
        if name != table.active
    ]
    if place := names.index(table.active):
        rows.append({"name": table.active, "index": place})
    columns = {"params": list(table.columns)}
    return [
        Command("config.configure", columns, source=table.source),
        *(Command("config.row", row, source=table.source) for row in rows),
    ]
