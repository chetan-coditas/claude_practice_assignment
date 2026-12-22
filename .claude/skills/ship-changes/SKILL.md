---
name: ship-changes
description: Ship pending local changes in this repo the project's required way - a dedicated branch, a commit, a push, and a pull request into main, then (once merged) switch back to main and pull. Use whenever changes are ready to be committed in this repo, or the user asks to commit, push, or open a PR. Never commit directly to main.
---

# Ship Changes

This repo never commits directly to `main`. Every change — code, docs,
`SPEC.md` updates, `Conversation/` transcript files, anything — goes
through a short-lived branch and a pull request, by explicit project
instruction. This skill is the fixed sequence for that.

## When to use this

- Any time there are uncommitted changes in this repo that are ready to
  be saved and shared (a finished feature, a doc update, new
  `Conversation/` turn files, etc.)
- The user asks to "commit", "push", "open a PR", or "ship this"

## Sequence

1. **Check state first.** Run `git status` (and `git branch --show-current`).
   If you're already on a non-`main` branch with relevant uncommitted
   work, you can reuse it instead of branching again. Never discard
   existing uncommitted work — stash or commit it first if it's unrelated.

2. **Create a branch from `main`.** Name it for what it contains, kebab
   case, with a short prefix describing the kind of change, e.g.:
   - `feature/<slug>` for product/feature work
   - `conversation/turns-<first>-<last>` for conversation-log batches
   - `fix/<slug>` for bug fixes
   - `docs/<slug>` for documentation-only changes

   ```bash
   git checkout -b <branch-name>
   ```

3. **Stage only the relevant files** (never a blanket `git add -A` or
   `git add .` — check `git status` and add files by name so unrelated
   scratch files, `.DS_Store`, or the `aidlc/` working tree don't ride
   along unless they're actually part of this change).

4. **Commit** with a message that explains *why*, not just *what*, and
   ends with the attribution line this session uses:

   ```bash
   git commit -m "$(cat <<'EOF'
   <concise summary line>

   <optional 1-3 sentences of context>

   Co-Authored-By: Claude Sonnet 5 <noreply@anthropic.com>
   EOF
   )"
   ```

5. **Push** with upstream tracking:

   ```bash
   git push -u origin <branch-name>
   ```

6. **Open a PR against `main`** with `gh pr create`, body ending in the
   project's standard footer:

   ```bash
   gh pr create --title "<title>" --body "$(cat <<'EOF'
   ## Summary
   - <bullet 1>
   - <bullet 2>

   ## Test plan
   - [ ] <how to verify>

   🤖 Generated with [Claude Code](https://claude.com/claude-code)
   EOF
   )"
   ```

7. **Bind the PR for CI/status visibility**: call `mcp__ccd_pr__get_status`
   (and `mcp__ccd_pr__bind_pr` with the PR URL if it reports `bound: false`).
   Tell the user the PR is open and ask whether to merge — do not merge
   without an explicit go-ahead in this conversation.

8. **On explicit merge instruction** ("merge it", "merge PR #N", etc.):

   ```bash
   gh pr merge <number> --squash --delete-branch
   ```

9. **Sync local `main`** after any merge, every time, without being asked
   again — this project's standing rule is "after PR merged, always pull
   main":

   ```bash
   git checkout main   # usually already done by gh pr merge's fast-forward
   git status --short
   git fetch --prune   # clears the deleted remote branch's stale ref
   git branch -a       # confirm the feature branch is gone locally and remotely
   ```

   Confirm to the user that `main` is up to date and the branch is
   cleaned up on both sides.

## Notes

- Squash-merge is the default for this repo (keeps `main` linear, one
  commit per PR). Don't use a different merge strategy unless asked.
- Never merge on your own initiative — only when the user explicitly
  says to merge this turn.
- If `gh pr create` warns about "uncommitted changes" (e.g. `.DS_Store`,
  `aidlc/`), that's expected — those are intentionally untracked and not
  part of the PR.
