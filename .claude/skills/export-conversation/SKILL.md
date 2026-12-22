---
name: export-conversation
description: Export the current Claude Code session's transcript and append it to this repo's Conversation/ folder as one .txt file per human turn, matching the existing numbering and format, then ship the new files via the ship-changes skill. Use when the user asks to export, save, or log the conversation, or to push the transcript to the Conversation folder.
---

# Export Conversation

This repo keeps a running, human-readable log of the conversation that
built it: one plain-text file per turn under `Conversation/`, named
`<NNN>_<slug>.txt`, numbered sequentially from `001`. This skill
produces the next batch of those files from the live session and ships
them with `ship-changes`.

## Steps

1. **Export the transcript.** Call
   `mcp__ccd_session_mgmt__export_transcript` with `session_id: "self"`.
   This writes a zip to the user's Downloads folder and returns its path
   — nothing is uploaded. That zip is a scratch artifact for this
   extraction step; it is never committed to the repo.

2. **Unzip it in the scratchpad** (not the project directory):

   ```bash
   mkdir -p <scratchpad>/transcript_export
   unzip -o <path-to-exported-zip> -d <scratchpad>/transcript_export
   ```

   The file of interest is `transcript.jsonl` inside it — one JSON
   object per line.

3. **Find the existing turn count.** List `Conversation/*.txt`, read the
   highest `<NNN>` prefix already present, and start numbering the new
   files at `<NNN> + 1`.

4. **Parse `transcript.jsonl` to find turn boundaries.** A genuine human
   turn is a JSON line where `type == "user"` **and**
   `message.content` is a plain string (not a list) — that excludes tool
   results, which are also `type: "user"` but carry `message.content` as
   a list of `tool_result` blocks. Each human-turn line's index marks the
   start of a new turn; the next human-turn line (or end of file) marks
   its end.

5. **For each turn, extract the assistant's visible output** from every
   `type == "assistant"` event between its boundaries. Walk each event's
   `message.content` blocks in order and keep only:
   - `type: "text"` blocks — append the trimmed text as its own line
     (skip if empty)
   - `type: "tool_use"` blocks — append `[used tool: <name>]` using the
     block's `name` field

   Skip `type: "thinking"` blocks entirely — they're never shown in the
   existing files.

6. **Write one file per turn** to `Conversation/`, named
   `<NNN zero-padded to 3 digits>_<slug>.txt`, where `<slug>` is the
   human turn's text: lowercased, non-alphanumeric runs collapsed to a
   single `-`, trimmed, keep at most the first 8 words joined by `-`.

   File contents, exactly:

   ```
   Turn <N>
   Timestamp: <the human turn event's "timestamp" field, verbatim>
   ============================================================

   USER:
   <human turn's message.content, trimmed>

   ASSISTANT:
   <one extracted line per line, in order>
   ```

   (60 `=` characters on the separator line, one blank line before
   `USER:` and before `ASSISTANT:`, file ends with a trailing newline.)

7. **Ship the new files.** Follow the `ship-changes` skill: branch named
   `conversation/turns-<first>-<last>` (e.g. `conversation/turns-013-015`),
   stage only the new `Conversation/*.txt` files, commit, push, open a PR
   against `main`, and wait for an explicit instruction to merge.

## Notes

- This only ever **appends** new turn files; it never edits or
  renumbers existing ones.
- The exported zip in Downloads is incidental output of the export tool,
  not a deliverable — don't reference its path to the user as if it were
  part of the repo.
- A turn exported while still in progress (e.g. the very turn that
  triggered this export) will show a partial `ASSISTANT:` section,
  cut off wherever the transcript was captured — that matches this
  project's existing convention and is expected, not a bug to fix.
