"""No steps; collect what all scenarios need of a CAD program, and build it at once.

See runner/docs/batch.md.

---
rules: [BUILD-04]
"""

from types import SimpleNamespace

from expect import check

from cbf.backends import BACKENDS
from runner.batch import Job, run

_done = {}
"""The results of every program: a dictionary by model."""


def programs(context):
    """Return the programs chosen with `-D cad=...`; without one, nothing is proven."""
    names = context.config.userdata.get("cad")
    assert names, (
        "choose a CAD program, for example: check.py library measure --cad all"
    )
    return [BACKENDS[name] for name in names.split(",")]


def results(context, picture=False, file="", may_fail=False):
    """Return what every program made of the model of this scenario, by its name.

    While collecting, this only remembers the job and returns nothing to judge. The file
    may have {ending} for the ending of a design file.
    """
    if hasattr(context, "jobs"):
        context.jobs.append((context.model, picture, file))
        return {}
    if not _done:
        jobs = _collect(context)
        for program in programs(context):
            _done[program.__name__] = run(program(), _for_program(program, jobs))
    collected = all(context.model in made for made in _done.values())
    check(collected, "a collected model", "one that collecting missed")
    found = {name: made[context.model] for name, made in _done.items()}
    for name, result in found.items():
        check(may_fail or not result.problem, "no problem", result.problem, name)
    return found


def _collect(context):
    """Run the steps of all chosen scenarios without a CAD program."""
    jobs, runner = [], context._runner
    for feature in runner.features:
        for scenario in feature.walk_scenarios():
            if scenario.should_run(context.config):
                jobs.extend(_jobs_of(scenario, runner))
    return jobs


def _jobs_of(scenario, runner):
    collecting = SimpleNamespace(config=runner.config, jobs=[])
    try:
        for step in scenario.all_steps:
            collecting.text = step.text
            match = runner.step_registry.find_match(step)
            values = {item.name: item.value for item in match.arguments}
            match.func(collecting, **values)
    except Exception:  # The scenario itself will fail on this step, and say why.
        pass
    return collecting.jobs


def _for_program(program, jobs):
    for model, picture, file in jobs:
        name = file.format(ending=program.design_ending)
        yield Job(model, picture, frozenset({name} if name else ()))
