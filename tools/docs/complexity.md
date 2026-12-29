---
id: ARCH-COMPLEXITY-01
title: A file says how complex it may be, and growing beyond that gives a warning
status: accepted
proven_by: [tools/tests/unit/test_complexity.py]
---

# A file says how complex it may be, and growing beyond that gives a warning

**Problem.** A file grows a little with every change, and nobody notices when it starts to
do more than one thing. A fixed limit does not work either: some files are long
and still easy to follow.

**Choice.** A file has a level: `low`, `medium` or `high`. Without a word about it, the level
is `low`. A file that needs more says so in its header, and says why:

```python
"""Give every basic shape its final position.

---
complexity: medium
reason: One function has a case for every kind of node.
"""
```

| Level | Lines below the text at the top | Choices in one function |
| --- | --- | --- |
| `low` | 150 | 6 |
| `medium` | 250 | 10 |
| `high` | 400 | 15 |

The text at the top does not count, so a good explanation costs nothing.
`tools/complexity.toml` holds the limits. Ruff counts the choices, such as `if`, `for` and
`case` (its rule C901).

`check.py library complexity` gives a warning, and never fails. It is a question: does this
file do more than one thing? If so, split it. If not, choose a higher level and write the
reason.
