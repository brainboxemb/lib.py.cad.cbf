"""Load a model file, and measure it in a CAD program when you choose one.

---
architecture: [ARCH-MODEL-01]
"""

import argparse
import sys
from pathlib import Path

from cbf.backends import BACKENDS
from cbf.errors import CbfError
from cbf.forge import Forge


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="python -m cbf", description=__doc__.split("\n---")[0]
    )
    parser.add_argument("model", type=Path, help="a Python file that sets `model`")
    parser.add_argument("--backend", choices=BACKENDS)
    arguments = parser.parse_args()
    forge = Forge(BACKENDS[arguments.backend]() if arguments.backend else None)
    try:
        model = forge.load_model(arguments.model)
        if not arguments.backend:
            print(model)
            return 0
        with forge:
            forge.build(model)
            for solid in forge.measure():
                print(solid)
    except CbfError as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
