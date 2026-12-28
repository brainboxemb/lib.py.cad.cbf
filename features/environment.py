"""Choose the CAD programs.

Without `-D cad=...` the scenarios tagged @cad are left out.
"""

from cbf.backends import BACKENDS


def before_all(context):
    names = context.config.userdata.get("cad", "")
    context.backends = [BACKENDS[name] for name in names.split(",") if name]


def before_scenario(context, scenario):
    if "cad" in scenario.effective_tags and not context.backends:
        scenario.skip("needs a CAD program")
