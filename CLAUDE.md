# Project Instructions

This is the **Incident Command Board** project — a localhost incident
coordination tool for engineering teams. See [SPEC.md](SPEC.md) for the
product spec (core features, out of scope, success criteria).

## Git workflow (mandatory)

**Never commit directly to `main`.** Every change — code, `SPEC.md`
edits, `Conversation/` transcript files, anything — goes through:

1. A dedicated branch off `main`
2. A commit
3. A push
4. A pull request into `main`
5. After the PR is merged, switch to `main` and pull, always — without
   being asked again

Use the **`ship-changes`** skill (`.claude/skills/ship-changes/SKILL.md`)
for the exact sequence and commit/PR message conventions. Only merge a
PR when explicitly told to in the conversation.

## Conversation logging

This repo keeps a running, human-readable transcript of the conversation
that built it, under [`Conversation/`](Conversation/) — one plain-text
file per turn, named `<NNN>_<slug>.txt`, numbered sequentially from
`001`. When asked to export or log the conversation, use the
**`export-conversation`** skill
(`.claude/skills/export-conversation/SKILL.md`), which extracts new
turns from the live session, appends them in that same format, and
ships them via `ship-changes`.

## Stack

Python (Flask) + SQLite, run locally — no external services, no auth,
no deployment. See `SPEC.md` for the full feature list.
