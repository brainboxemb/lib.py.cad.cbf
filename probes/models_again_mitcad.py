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


EXPECTED = {"all": "?", "limit": "?"}
HERE = Path(__file__).parent
G = "https://github.com/brainboxemb/"


def sh(text):
    done = subprocess.run(text, shell=True, capture_output=True, text=True)
    return (done.stdout + done.stderr[-600:]).strip()


def models(source, root):
    return sh(f"PYTHONPATH={source} {sys.executable} {HERE}/_cmp_temporary.txt mitcad {root}")




LIMIT = """
import cbf
from cbf import *
from cbf.backends import MitCad
from cbf.backends.base import Command
deep = Parameter(3)
bar = Box(100, 20, 10, anchor=Anchor.TOP)
slot = Box(5, 50, deep, anchor=Anchor.TOP)
for x in (-45, 45):
    with MitCad() as cad:
        cad.send(cad.translate(((bar - slot) + Box(4, 4, 20).at(x=x)).node))
        try:
            cad.design.run(Command("set_parameter", {"name": "deep", "value": "20"}))
        except Exception as e: print(str(e)[:200])
        print(x, [round(one.volume, 2) for one in cad.measure()], end=" || ")
"""


def limit():
    Path("/tmp/limit.py").write_text(LIMIT)
    return sh(f"{sys.executable} /tmp/limit.py")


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
    return {"limit": str(limit()), "all": " || ".join([said[-200:], f"same {a == b} {c == d} {count}", *lines[:20], *errors, "w88", *e.splitlines()])[:6000]}
