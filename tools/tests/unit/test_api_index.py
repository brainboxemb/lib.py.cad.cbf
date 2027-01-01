"""The page with the whole API is made from the definitions.

---
architecture: [ARCH-TRACE-01]
"""

from tools.areas import Area
from tools.trace import api_index, links


def test_the_page_of_the_api_says_where_you_use_an_option(tmp_path):
    """Checks that you can see that an option belongs to a function, also when the
    function takes one of several layouts.

    ---
    given: hole, which takes a Thread, pattern, which takes a Layout, and both options.
    expect: every definition once, and the function behind the option that it takes.
    """
    texts = {
        "operations/hole": "{id: A, name: hole, code: cbf.Solid.hole, summary: Drill.,"
        " parameters: [{name: thread, type: Thread | None}]}",
        "operations/pattern": "{id: B, name: pattern, code: cbf.Solid.pattern,"
        " summary: Repeat., parameters: [{name: layout, type: Layout}]}",
        "options/thread": "{id: C, name: Thread, code: cbf.Thread, summary: M6.}",
        "options/linear": "{id: D, name: Linear, code: cbf.Linear, summary: A row.}",
    }
    for name, text in texts.items():
        path = tmp_path / "api" / f"{name}.yml"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, "utf-8")

    page = api_index.write(links.read(Area("library", tmp_path, tmp_path, python=())))

    hole = "[`Solid.hole`](operations/hole.yml)"
    assert f"| [`Thread`](options/thread.yml) | M6. | {hole} |" in page
    pattern = "[`Solid.pattern`](operations/pattern.yml)"
    assert f"| [`Linear`](options/linear.yml) | A row. | {pattern} |" in page
    assert page.count("\n| [") == len(texts)
