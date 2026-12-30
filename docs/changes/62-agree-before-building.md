# Agree on a change in a file before it is built

## What it is for

While the center coupler of CBPF was written again for CBF, three things with parameters did not work. One was a known
limit, but only as *Later* in a design document. The owner could not see where the mistakes were.

`CONTRIBUTING.md` already asked for an issue first. The last twelve pull requests (#45 to #56) had none, and nothing
noticed that.

## How it works

- Every mistake and every new function gets an issue, and a file here, before the code.
- The owner agrees on new functions, other results, the architecture, and on what is not solved. A repair to what the
  documents already say does not wait.
- Every known limit has an issue and a line in [what CBF cannot do](../guide/limits.md).
- GitHub refuses a pull request without an issue that has a file, or a reason why there is none.
- `CLAUDE.md` points to these rules, because Claude reads that file by itself.

Not part of it: the same check in the catalog, the editor and the workspace.

## Different from CBPF

The idea is the same: describe, agree, build. The file says what and why, and the pull request what was done.

Left out: numbered steps, frozen copies, reports afterwards, keeping times, and a command to merge. The policy there has
more than 4400 words. That is too much to read before every change.

New: the check on GitHub, and one page with the limits.

## What it means for existing models

Nothing.

## Ready when

- The rules, the parts of a file and the page with limits are there, and every *Later* in the design has an issue.
- Tests show which descriptions of a pull request are refused.
