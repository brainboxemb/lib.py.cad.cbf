"""Build every example in a CAD program and keep what came out of it."""

import json
import shutil
from dataclasses import asdict
from pathlib import Path

from cbf.backends import BACKENDS
from cbf.errors import CbfError
from cbf.forge import Forge
from tools.areas import Area


def run(area: Area, output: Path, programs: list[str], word: str = "") -> int:
    """Build the examples with word in their folder or name, and count them.

    A refusal is part of the result, so that the page can show it.
    """
    if output.exists():
        shutil.rmtree(output)
    count = 0
    for program in programs:
        folder = output / program
        folder.mkdir(parents=True, exist_ok=True)
        for path in sorted(area.examples.rglob("*.py")):
            place = path.relative_to(area.examples).with_suffix("")
            if word not in place.as_posix():
                continue
            count += 1
            result = {"commands": [], "solids": [], "problem": ""}
            target = folder / place
            target.parent.mkdir(parents=True, exist_ok=True)
            backend = BACKENDS[program]()
            forge = Forge(backend)
            try:
                model = forge.load_model(path)
                result["commands"] = [
                    {"name": command.name, "params": command.params}
                    for command in backend.translate(model)
                ]
                with forge:
                    forge.build(model)
                    result["solids"] = [asdict(solid) for solid in forge.measure()]
                    target.with_suffix(".png").write_bytes(forge.picture())
            except CbfError as error:
                result["problem"] = str(error)
            text = json.dumps(result, indent=1)
            target.with_suffix(".json").write_text(text, encoding="utf-8")
    return count
