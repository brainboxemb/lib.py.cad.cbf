"""Check the library, the runner or the tools. See tools/README.md.

---
architecture: [ARCH-CHECK-01]
"""

import sys

from tools.check import main

if __name__ == "__main__":
    sys.exit(main())
