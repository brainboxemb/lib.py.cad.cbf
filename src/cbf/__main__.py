"""Load a model file, and measure it in a CAD program when you choose one.

---
architecture: [ARCH-MODEL-01]
"""

import argparse
import sys
from importlib.metadata import version
from pathlib import Path

from cbf.backends import BACKENDS
from cbf.backends.units import MILLIMETERS
from cbf.errors import CbfError
from cbf.forge import Forge


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="python -m cbf", description=__doc__.split("\n---")[0]
    )
    parser.add_argument("--version", action="version", version=f"CBF {version('cbf')}")
    parser.add_argument("model", type=Path, help="a Python file that sets `model`")
    parser.add_argument("--backend", choices=BACKENDS)
    parser.add_argument(
        "--units", choices=MILLIMETERS, default="mm", help="what the numbers mean"
    )
    parser.add_argument(
        "--model-path",
        type=Path,
        action="append",
        default=[],
        metavar="FOLDER",
        help="where to find the models that this one imports; you can repeat it",
    )
    arguments = parser.parse_args()
    backend = arguments.backend and BACKENDS[arguments.backend](arguments.units)
    try:
        forge = Forge(backend, model_path=arguments.model_path)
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
