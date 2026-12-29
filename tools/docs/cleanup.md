---
id: ARCH-CLEAN-01
title: A branch goes when its pull request is merged, and never when that is not certain
status: accepted
proven_by: [tools/tests/unit/test_cleanup.py, tools/tests/integration/test_delete_branch.py]
---

# A branch goes when its pull request is merged, and never when that is not certain

**Problem.** Every pull request leaves a branch behind. After two days there were more than
forty, and nobody could see which of them still mattered. But a branch that was removed by
mistake is hard to get back.

**Choice.** The workflow `Cleanup` removes a branch in two cases:

- its last commit is the last commit of a pull request that was merged into `main`;
- it is `build/pr-X`, and pull request X is closed. Its page goes with the next `Publish`.

It never removes `main`, `gh-pages`, another `build/` branch, or a branch that an open pull
request comes from or goes to.

- We compare the last commit, because a squash leaves no trace of the branch in `main`. Work
  that was added after the merge has another commit, so that branch stays.
- A pull request that was merged into another branch does not count, because its work may
  never have reached `main`.
- Git deletes the branch only when that commit is still the last one. A push at the same
  moment wins.
- When a pull request closes, only its own branches go. Started by hand, the workflow looks at
  all branches. It then only shows what it would remove, until you choose `delete`. It also
  names the branches that you must judge yourself.

**Not chosen.** GitHub has a setting that removes a branch after a merge. It does not know the
`build/` branches, and does nothing for branches that are already there.

**Other repositories.** The [catalog](https://github.com/brainboxemb/catalog.cad.cbf) and
[CBF Remote](https://github.com/brainboxemb/tool.rs.cbf.remote) can call this workflow, so the
rules are only here. It always runs the code of `main` of CBF, never that of a pull request.
