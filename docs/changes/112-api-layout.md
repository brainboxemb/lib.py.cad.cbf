# Keep operations apart from what you give them

## What it is for

Someone who opens `api/solid/operations/` sees `split`, `shell` and `thread` in one list. The first two you call on a
solid. `Thread` you only give to `hole`, and by itself it does nothing. The file names do not show the difference.

All 112 definitions were compared with the folder they are in:

| Folder | What is mixed |
| --- | --- |
| `solid/operations/` | 12 operations, and 4 options of `hole`: `Thread`, `Countersink`, `Counterbore`, `DrillPoint` |
| `forge/` | 9 things that you make or call, and 3 answers that you get: `Message`, `ListedFile`, `ListedImport` |
| `component/` | making a component, and what you give it: `Material`, `Materials`, `Compensation` |
| `geometry/` | nothing: these are all things that you give to something else, but you cannot see to what |

The operations of `sketch/` and `component/` are not mixed.

## How you write it

Nothing changes in a model: `plate.hole(this.top, Thread("M6"))` stays as it is. Only files move.

```text
api/
  README.md            new: the whole API on one page
  solid/
    shapes/
    operations/        only what you call on a solid: split, shell, hole, fillet, ...
      hole_params/     new: thread, countersink, counterbore, drill_point
    edges/
    placement/
  forge/               only what you make or call
    results/           new: message, listed_file, listed_import
```

- **The rule for a folder.** `operations/` has only what you call on a shape. What you only give to one
  operation is in a folder beside it, such as `hole_params/` beside `hole.yml`. What several functions
  use stays in `geometry/`.
- **The page `api/README.md`.** One table for each folder, with the name, the summary, and for an option *Used by*, with
  a link. So `Thread` says `hole`, and `Axis` says `Cylinder`, `Cone`, `revolve` and the others. `python -m tools.trace`
  writes it from the definitions, as it does for the index of the probes, and a test checks that it is not old.
- `component/` and `geometry/` keep their files. They are small, and *Used by* gives the answer there.

Not part of it: other names in Python, and the text of the definitions.

## What it means for existing models

Nothing. A link from elsewhere to one of the seven files that move no longer works. No such link was found in the
guide, CBF Editor, the catalog or the workspace.

`features/` has the same folders as `api/`, so `features/forge/message.feature` moves to `features/forge/results/`. The
rules about the options of a hole stay in `hole.feature`, because `hole` has them too.

## Tests

- Every function in `solid/operations/`, `sketch/operations/` and `component/operations/` is a method of a shape or a
  component. With the files of today this test fails on exactly the four options of `hole`.
- `api/README.md` is the same as what the tool writes, and has every definition once.
- The tests that compare `api/` with the code and with `features/` still pass.

## Ready when

- These tests pass, and the files are in the new folders.
- [The layout of api](../architecture/api.md#the-layout-of-api) has the new folders and the rule.
- The guide and the README link to the page with the whole API.
