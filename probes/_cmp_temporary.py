"""usage: cmp.py solidcraft|mitcad ROOT... ; prints a line for every model and configuration."""
import sys, warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import os
def one(job):
    cad, file, paths = job
    from cbf import ir
    from cbf.backends import Command, MitCad, SolidCraft
    from cbf.forge import Forge
    warnings.simplefilter("ignore")
    name = "/".join(Path(file).parts[-2:])
    out = []
    def line(tag, solids):
        v = sum(s.volume for s in solids)
        lo = [round(min(s.minimum[i] for s in solids), 3)+0 for i in range(3)]; hi = [round(max(s.maximum[i] for s in solids), 3)+0 for i in range(3)]
        out.append(f"{name} {tag} {len(solids)} {v:.3f} {lo} {hi}")
    try:
        with (MitCad() if cad == "mitcad" else SolidCraft()) as b:
            node = Forge(b, model_path=paths).load_model(file)
            b.send(b.translate(node)); line("-", b.measure())
            if isinstance(node, ir.Configurations):
                for row in node.rows:
                    if cad == "mitcad": b.design.run(Command("apply_configuration", {"name": row.name}))
                    else: b.send([Command("config.activate", {"row": row.name})])
                    line(row.name, b.measure())
    except Exception as e:
        out.append(f"{name} ERROR {type(e).__name__} {str(e)[:250]}")
    return "\n".join(out)
if __name__ == "__main__":
    cad, *roots = sys.argv[1:]
    jobs = []
    for root in roots:
        folders = sorted({str(p.parent) for p in Path(root).rglob("*.py")})
        for f in sorted(Path(root).rglob("*.py")):
            if "\nmodel = " in f.read_text("utf-8"): jobs.append((cad, str(f), folders))
    with ProcessPoolExecutor(4) as pool:
        for text in pool.map(one, jobs): print(text, flush=True)
