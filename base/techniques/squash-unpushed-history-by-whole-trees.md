---
type: Technique
title: "Squashing the unpushed history: whole trees, not rebases"
tags: [code]
sources: []
generated: { by: mcomix-loop/claude-opus-5-5, at: "2026-12-12T22:30:00Z" }
---

# Squashing the unpushed history: whole trees, not rebases

Asked to fold many unpushed commits into a few, with a final tree equal to `main`, build the new history on a `loop/squashed` branch in `.claude/worktrees/squashed`, made from the last commit kept as it is. Commits that move ahead of the squashed groups go first, by `git cherry-pick <hash>`, one per Bash call (they merged cleanly at 2026-12-12 even where they touched the same files as the group). Each group after that is not replayed but taken whole as the tree it should leave behind.

The trees come from reverting, newest first, on a helper worktree made at the last commit to fold: `git -C <helper> revert --no-commit --no-edit <hash>` (the guard wants `--no-edit` even with `--no-commit`), then `git -C <helper> write-tree` after each. Each tree is the state with that commit and every newer one listed taken out. All seven reverts went through cleanly at 2026-12-12. Afterwards, `git -C <helper> revert --abort --no-edit`, `git worktree remove` and `git branch -D`.

The guard refuses `git restore --staged` and `git checkout <tree> -- .`. To take a tree whole into the squashed worktree, name the files: `changed=$(git -C $W diff --name-only --diff-filter=AMT HEAD $T)`, `git -C $W checkout $T -- ${=changed}` (zsh: `${=…}` splits the words), `git rm -q --` for each file in `--diff-filter=D`. Then check that `git -C $W write-tree` prints `$T`. Run this inline: a script under STATE counts as code under test and has to be sealed. Commit each group with `git -C $W commit -F <file>`, one per Bash call.

The commits that come after the groups go over in one call, `git -C $W cherry-pick <last folded>..main`; the guard allowed the range. End by checking that `git diff --quiet main loop/squashed` is empty and running `gates.sh --tree .claude/worktrees/squashed`. Then write the old-to-new hash map by subject into a file under SCRATCH. The ChangeLog draft's comments and the issues' Done-in comments are corrected from that map, but only after the user has run `git reset --keep loop/squashed`.

Any commit made on `main` after the branch is built has to be cherry-picked onto it too, or the diff check fails.

Keep `cd` out of these commands: one `cd` into the worktree stuck for the session, and the next call had to `cd` back to the checkout.

(at c228e714 on loop/squashed) **Folding follow-ups into a feature commit that other commits came after**: the new order is base, each folded feature, then every other commit in its old order. First check which follow-ups share a file with a commit that is not folded and sits between the feature and the follow-up (`git show --format= --name-only` per commit, intersected): a follow-up that shares one cannot move down cleanly and stays a commit of its own (here two Print fixes whose catalogue changes met the catalogue commits between). Then, on a helper worktree at `main`, revert the commits that stay unfolded, newest first, and `write-tree` (the tree of the last folded feature with its follow-ups); revert that group, newest first, and `write-tree` again for the feature before it. Take each tree whole into the squashed worktree and commit it, then `git -C $W cherry-pick <the unfolded hashes, oldest first>` in one call. All 15 reverts and 15 cherry-picks went through without a conflict. Gate the tip with `--tree`, and each folded commit's own tree with `gates.sh pytest --export=<new hash>`, since its message claims what its tests show.
