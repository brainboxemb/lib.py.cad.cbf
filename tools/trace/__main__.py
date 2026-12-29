"""Write the index of the probes again: python -m tools.trace.

---
architecture: [ARCH-TRACE-01]
"""

from tools.areas import LIBRARY
from tools.trace import links, probe_index

if __name__ == "__main__":
    page = LIBRARY.design / "probes.md"
    page.write_text(probe_index.write(links.read(LIBRARY)), "utf-8")
