"""Find the line of the model file that is running now.

---
architecture: [ARCH-ERROR-01]
"""

import inspect
from pathlib import Path

from cbf.ir import Source

_PACKAGE = str(Path(__file__).parents[1])


def model_line() -> Source:
    """Return the nearest line outside this package that led to the call."""
    frame = inspect.currentframe()
    while frame.f_back and frame.f_code.co_filename.startswith(_PACKAGE):
        frame = frame.f_back
    return Source(frame.f_code.co_filename, frame.f_lineno)
