"""Compare models with those of main (temporary).

---
id: PROBE-CUT-90
question: Do the models of the catalog and the workspace stay the same?
program: mitcad
version: 0.98.0
conclusion: >-
  Temporary.
---
"""

import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


EXPECTED = {}
HERE = Path(__file__).parent
G = "https://github.com/brainboxemb/"


def sh(text):
    done = subprocess.run(text, shell=True, capture_output=True, text=True)
    return (done.stdout + done.stderr[-600:]).strip()


def models(source, root):
    return sh(f"PYTHONPATH={source} {sys.executable} {HERE}/_cmp_temporary.txt mitcad {root}")




def observe():
    said = sh(
        "rm -rf /tmp/t; mkdir /tmp/t; cd /tmp/t;"
        + "".join(f"curl -sL {G}{r}/archive/{c}.tar.gz | tar xz;" for r, c in (
            ("catalog.cad.cbf", "main"), ("workspace.cad.cbf", "main"),
            ("lib.py.cad.cbf", "main"),
            ("workspace.cad.cbf", "be0a8ce144cf4211e8a8399463505101221eb7d8")))
        + "mv workspace.cad.cbf-be0* w88; cd w88; "
        + f"patch -p1 < {HERE}/_88_temporary.patch; ls /tmp/t")
    new, old = HERE.parent / "src", "/tmp/t/lib.py.cad.cbf-main/src"
    jobs = [(new, "/tmp/t/catalog.cad.cbf-main/models"), (old, "/tmp/t/catalog.cad.cbf-main/models"),
            (new, "/tmp/t/workspace.cad.cbf-main/models"), (old, "/tmp/t/workspace.cad.cbf-main/models"),
            (new, "/tmp/t/w88/models")]
    with ThreadPoolExecutor(3) as pool:
        a, b, c, d, e = pool.map(lambda job: models(*job), jobs)
    lines = [f"- {x}" for x in (b + "\n" + d).splitlines() if x not in (a + "\n" + c)]
    lines += [f"+ {x}" for x in (a + "\n" + c).splitlines() if x not in (b + "\n" + d)]
    errors = [x[:200] for x in (a + "\n" + c).splitlines() if "ERROR" in x]
    count = len((a + "\n" + c).splitlines())
    for x in [said[-300:], f"same: {a == b} {c == d}, {count} lines", *lines[:30], "errors", *errors, "w88", *e.splitlines()]:
        print("##", x[:330], flush=True)
    return {"said": "see above", "all": " || ".join([said[-200:], f"same {a == b} {c == d} {count}", *lines[:20], *errors, "w88", *e.splitlines()])[:6000]}
