"""Turn a model tree into commands for a CAD program.

---
architecture: [ARCH-BACKEND-01]
"""

from cbf.backends.base import Backend, Command, Measurement
from cbf.backends.messages import Message
from cbf.backends.mitcad import MitCad
from cbf.backends.solidcraft import SolidCraft

BACKENDS: dict[str, type[Backend]] = {"solidcraft": SolidCraft, "mitcad": MitCad}

__all__ = [
    "BACKENDS",
    "Backend",
    "Command",
    "Measurement",
    "Message",
    "MitCad",
    "SolidCraft",
]
