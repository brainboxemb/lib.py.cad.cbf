"""Write the pages of the probes and the API again: python -m tools.trace.

---
architecture: [ARCH-TRACE-01]
"""

from tools.areas import LIBRARY
from tools.trace import api_index, links, probe_index

if __name__ == "__main__":
    trace = links.read(LIBRARY)
    (LIBRARY.design / "probes.md").write_text(probe_index.write(trace), "utf-8")
    (LIBRARY.api / "README.md").write_text(api_index.write(trace), "utf-8")
