"""Mirror and repeat steps in MitCAD.

---
id: PROBE-MIRROR-90
question: Can MitCAD mirror a cut and a join, and repeat a hole of its own?
program: mitcad
version: 0.98.0
conclusion: >-
  Measured for issue 82 and 96.
---
"""

import math
import sys
from concurrent.futures import ThreadPoolExecutor

from cbf import Box, Countersink, Cylinder, Edges, Linear, Parameter, Outline, Plane, Sketch, Circle, Thread
from cbf.backends import Command, MitCad, SolidCraft
from cbf.backends.mitcad.patterns import repeat as mit_repeat
from cbf.backends.plan import Flip, Grid
from cbf import ir
from cbf.ir import Frame

WHICH = "mitcad"
PLATE = 200 * 40 * 10
HOLE = lambda d: math.pi * d * d / 4 * 10
size = Parameter(8)
YZ = Flip(Plane.YZ.frame)
ROW = Grid((ir.Way(4, (20.0, 0.0, 0.0)),))


def plate():
    return Box(200, 40, 10).at(z=-5)


def steps(model_of, *names):
    """The commands up to the pattern that CBF makes, and the steps that it repeats."""
    commands = model_of()
    last = commands[-1]
    if WHICH == "mitcad":
        return commands[:-1], last.params["def"]["objects"]["features"]
    return commands[:-1], last.params["features"]


def backend():
    return MitCad() if WHICH == "mitcad" else SolidCraft()


def run(commands, features, layout, rim=None, change=None):
    """Send the steps, repeat them natively, and measure; then change a size."""
    with backend() as cad:
        cad.send(commands)
        raw = cad._open() if WHICH == "solidcraft" else cad.design
        if rim:
            features = [*features, chamfer(raw, rim)]
        if WHICH == "mitcad":
            made = mit_repeat(layout, "features", features, None)
            raw.run(Command("add_feature", {"uid": "F90", "def": made}))
        elif isinstance(layout, Flip):
            raw.cmd.solid.mirror(features=features, plane="YZ", name="Again")
        else:
            raw.cmd.solid.pattern.rectangular(
                features=features, dir1=[1, 0, 0], count1=4, spacing1=20, name="Again")
        found = [total(cad)]
        if change:
            name, value = change
            if WHICH == "mitcad":
                raw.run(Command("set_parameter", {"name": name, "value": value}))
            else:
                raw.cmd.parameters.change(name=name, expression=value)
            found.append(total(cad))
        return found


def total(cad):
    return (round(sum(one.volume for one in cad.measure()), 2), len(cad.measure()))


def chamfer(raw, rim):
    x, d = rim
    if WHICH == "solidcraft":
        raw.cmd.solid.chamfer(edges=[[x + d / 2, 0, 0]], distance=1, name="Rim")
        return "Rim"
    names = [e["name"] for e in raw.query("edges", body="F1.b0")]
    wall = [n for n in names if "top" in n and "hole0.wall" in n]
    made = {"type": "chamfer", "body": "F1.b0", "edges": wall,
            "size": {"type": "equal_distance", "distance": 1}}
    raw.run(Command("add_feature", {"uid": "F80", "def": made}))
    return "F80"


def send(model):
    return backend_translate(model)


def backend_translate(model):
    return (MitCad() if WHICH == "mitcad" else SolidCraft()).translate(model.node)


def stepped(make):
    """A model with cuts and joins: let CBF make the pattern, and leave that out."""
    return steps(lambda: backend_translate(make()))


def drilled(**how):
    """A model with a Hole of the program itself."""
    d = how.pop("d", 6)
    one = {} if "thread" in how else {"d": d}
    p = plate()
    commands = backend_translate(p.hole(p.top, at=(-60, 0), **one, **how))
    if WHICH == "mitcad":
        return commands, [commands[-1].params["uid"]]
    commands[-1].params["name"] = "Drill"
    return commands, ["Drill"]


two = Linear(2, x=10)


def ring():
    """Join a shape with a hole of its own: a separate body and a combine."""
    boss = Cylinder(d=16, h=6) - Cylinder(d=8, h=20)
    commands = backend_translate(plate() + boss.at(x=-60, z=3))
    if WHICH == "mitcad":
        return commands, [commands[-1].params["uid"]]
    commands[-1].params["name"] = "Ring"
    return commands, ["Ring"]


def corner():
    """The L-shape of #98, cut through everything."""
    p = plate()
    with Sketch(p.top) as s:
        Outline(-28, -15).right(14).up(5).left(8).up(9).left(6).close()
    tool = s.extrude(through_all=True)
    return (p - tool).pattern(tool, two)


def cut():
    tool = Cylinder(d=size, h=30).at(x=-60)
    return (plate() - tool).pattern(tool, two)


def join():
    tool = Cylinder(d=8, h=6).at(x=-60, z=3)
    return (plate() + tool).pattern(tool, two)


def cut_rim():
    p, tool = plate(), Cylinder(d=8, h=30).at(x=-60)
    one = p - tool
    done = one.chamfer(1, Edges.between(p.top, tool.side))
    return done.pattern([tool, done], two)


def through():
    p = plate()
    with Sketch(p.top) as s:
        Circle(d=8).at(x=-60)
    tool = s.extrude(through_all=True)
    return (p - tool).pattern(tool, two)


def clevis():
    """An ear, a boss on it, and a bore through both."""
    ear = Box(10, 40, 30).at(x=-60, z=15)
    boss = Box(5, 16, 16).at(x=-67.5, z=15)
    bore = Box(30, 8, 8).at(x=-65, z=15)
    a = plate() + ear
    b = a + boss
    c = b - bore
    return c.pattern([ear, boss, bore], Linear(2, x=30))


def row():
    tool = Cylinder(d=8, h=30).at(x=-60)
    once = (plate() - tool).pattern(tool, Linear(3, x=15))
    return once.pattern([tool, once], Linear(2, y=12))


RIM = lambda d: math.pi * (((d / 2 + 1) ** 3 - (d / 2) ** 3) / 3 - (d / 2) ** 2)
SINK = lambda: HOLE(6) + math.pi * ((6**3 - 3**3) / 3 - 9 * 3)
CASES = {
    "mirror cut, d 8 -> 6": (lambda: run(*stepped(cut), YZ, change=("size", "6")),
        [PLATE - 2 * HOLE(8), PLATE - 2 * HOLE(6)]),
    "mirror join": (lambda: run(*stepped(join), YZ), [PLATE + 2 * math.pi * 16 * 6]),
    "mirror cut and rim": (lambda: run(*stepped(cut_rim), YZ), [PLATE - 2 * (HOLE(8) + RIM(8))]),
    "mirror through cut (#98)": (lambda: run(*stepped(through), YZ), [PLATE - 2 * HOLE(8)]),
    "mirror the L of #98": (lambda: run(*stepped(corner), YZ), [PLATE - 2 * 1240]),
    "mirror a combine": (lambda: run(*ring(), YZ), [PLATE + 2 * math.pi * (64 - 16) * 6]),
    "row of a combine": (lambda: run(*ring(), ROW), [PLATE + 4 * math.pi * (64 - 16) * 6]),
    "mirror ear, boss, bore": (lambda: run(*stepped(clevis), YZ),
        [PLATE + 2 * (10 * 40 * 30 + 5 * 256 - 15 * 64)]),
    "mirror a row": (lambda: run(*stepped(row), YZ), [PLATE - 6 * HOLE(8)]),
    "mirror Hole": (lambda: run(*drilled(), YZ), [PLATE - 2 * HOLE(6)]),
    "row of Hole": (lambda: run(*drilled(), ROW), [PLATE - 4 * HOLE(6)]),
    "row of countersunk Hole": (lambda: run(*drilled(head=Countersink(12)), ROW), [PLATE - 4 * SINK()]),
    "row of blind Hole": (lambda: run(*drilled(depth=5), ROW), [PLATE - 2 * HOLE(6)]),
    "row of tapped Hole": (lambda: run(*drilled(thread=Thread("M6")), ROW), None),
    "row of Hole and rim": (lambda: run(*drilled(), ROW, rim=(-60, 6)), [PLATE - 4 * (HOLE(6) + RIM(6))]),
}


def one(item):
    name, (work, hand) = item
    try:
        found = work()
    except Exception as error:  # noqa: BLE001 - we want to see every answer
        found = f"{type(error).__name__}: {str(error)[:400]}"
    return f"{name}\n    found {found}\n    hand  {hand and [round(h, 2) for h in hand]}"



EXPECTED = {"all": ""}


def observe():
    with ThreadPoolExecutor(4) as pool:
        return {"all": " | ".join(pool.map(one, CASES.items())).replace("\n", " ")}
