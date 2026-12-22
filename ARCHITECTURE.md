# Architecture — Incident Command Board

Companion to [PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md),
[SPEC.md](SPEC.md) and [DESIGN.md](DESIGN.md). This document describes how
the running application is put together: its components, request flow, and
data model.

## High-level shape

The app is a classic server-rendered monolith: one Flask process, one
SQLite file, no client-side JavaScript, no separate API/frontend split.
Every page load and every form submission is a full HTTP round trip.

```
┌─────────────────────────────────────────────────────────┐
│                        Browser                            │
│   (plain HTML forms — GET for pages, POST for writes)     │
└───────────────────────────┬────────────────────────────┘
                             │ HTTP
                             ▼
┌─────────────────────────────────────────────────────────┐
│                     Flask app (app.py)                    │
│  Routes receive the request, read form fields, validate,  │
│  call db.py, then render a template or redirect.           │
└───────────────────────────┬────────────────────────────┘
                             │ function calls
                             ▼
┌─────────────────────────────────────────────────────────┐
│                      db.py                                 │
│  Opens a sqlite3 connection per call, runs raw SQL,        │
│  returns sqlite3.Row objects (dict-like).                  │
└───────────────────────────┬────────────────────────────┘
                             │ SQL
                             ▼
┌─────────────────────────────────────────────────────────┐
│                   incidents.db (SQLite file)               │
│  Tables: incidents, timeline_entries, action_items,         │
│          responders                                         │
└─────────────────────────────────────────────────────────┘
```

## Components

### `app.py` — Flask application / routes

Owns every HTTP route and all request-level concerns: reading
`request.form`, basic validation (e.g. required title, severity must be
one of `SEV1`/`SEV2`/`SEV3`), and choosing what to render. It contains no
SQL — every read or write goes through a function in `db.py`. On startup
(`if __name__ == "__main__"` and at import time) it calls `db.init_db()` so
the schema exists before the first request.

Pattern for every write route: validate → call a `db.*` function → `302
redirect` back to a `GET` page (post/redirect/get), so refreshing the
incident page never resubmits a form.

### `db.py` — data access layer

The only module that touches SQLite. Responsibilities:

- `get_connection()` — opens a new `sqlite3.Connection` per call, with
  `PRAGMA foreign_keys = ON` (SQLite doesn't enforce FKs by default) and
  `row_factory = sqlite3.Row` so rows can be read like dicts
  (`incident["title"]`) in both `app.py` and the templates.
- `init_db()` — executes `schema.sql` (idempotent `CREATE TABLE IF NOT
  EXISTS` statements).
- One function per operation (`create_incident`, `list_incidents`,
  `get_incident`, `update_incident_status`, `add_timeline_entry`,
  `list_timeline_entries`, `add_action_item`, `complete_action_item`,
  `list_action_items`, `add_responder`, `list_responders`). No ORM —
  each function is a short, explicit SQL statement.
- Each function opens and closes its own connection via a `with
  get_connection() as conn:` block (commits on success, rolls back on
  exception). There is no persistent connection pool — acceptable for a
  single local user on SQLite.

### `schema.sql` — schema definition

Plain `CREATE TABLE IF NOT EXISTS` statements, executed once at startup.
No migrations framework; schema changes mean editing this file (existing
SQLite files won't retroactively pick up column changes to already-created
tables).

### `templates/` — presentation layer

Server-rendered Jinja2 templates, all extending `base.html` (shared
layout + inline CSS, no separate stylesheet or build step):

- `index.html` — incident list (active incidents first).
- `new_incident.html` — the creation form, re-rendered with validation
  errors if the submission was invalid.
- `incident.html` — the detail page: status-change form, responders list
  + add form, action items list + add/complete forms, timeline list +
  post form. This is the busiest page — it's where most of the writes
  happen.
- `postmortem.html` — renders the Markdown postmortem for display; the
  same content is also servable as a raw `.md` file download
  (`?download=1`).

No JavaScript is used anywhere; all interactivity is standard HTML forms
and links.

### `incidents.db` — SQLite database file

Created on first run in the project root. Because it's a file on disk (not
in-memory), data survives app restarts — this directly satisfies the
SPEC's success criterion that no data is lost without the app being
restarted.

## Data model

Four tables, all owned by `incidents` via `incident_id` foreign keys with
`ON DELETE CASCADE`:

```
incidents
├── timeline_entries   (append-only; kind = 'update' | 'status_change')
├── action_items       (status = 'Open' | 'Done')
└── responders         (name + free-text role)
```

Key design choices (see [DESIGN.md](DESIGN.md) for full column lists):

- **One timeline table, not two.** A status change is written as a
  `timeline_entries` row with `kind = 'status_change'` in the same
  operation that updates `incidents.status` — see
  `db.update_incident_status`. This means the detail page renders a
  single, correctly-ordered feed without merging two queries.
- **No `users` table.** Responder names and action-item owners are
  free-text strings on the row, matching the "no auth, no multi-user"
  scope — there's nothing to join against.
- **Postmortem is computed, not stored.** `GET
  /incidents/<id>/postmortem` builds its Markdown from the four tables at
  request time (see `app.postmortem`). There is no postmortem table and
  nothing to keep in sync — editing an incident's timeline after the fact
  (if that were allowed) would always be reflected in the next export.

## Request flow examples

**Creating an incident** (`POST /incidents/new`):
`app.new_incident` reads and validates `title`/`severity`/`description` →
on success calls `db.create_incident` (one `INSERT`, status defaults to
`Investigating`, `started_at` set to now) → redirects to
`/incidents/<id>`. On validation failure, re-renders `new_incident.html`
with the errors and the submitted values so nothing is lost.

**Changing status** (`POST /incidents/<id>/status`):
`app.change_status` validates the new status is one of
`db.STATUSES` → `db.update_incident_status` updates `incidents.status`
(and `resolved_at` if moving to `Resolved`) **and** inserts a
`status_change` timeline row, both inside the same connection/transaction
→ redirect back to the detail page.

**Viewing a postmortem** (`GET /incidents/<id>/postmortem`):
`app.postmortem` loads the incident plus its timeline, action items and
responders, assembles a Markdown string in memory, and either renders it
in `postmortem.html` or — if `?download=1` is present — returns it as a
`text/markdown` response with a `Content-Disposition: attachment` header
so the browser downloads it as `postmortem-<id>.md`.

## Testing

`testing/` holds a pytest suite (`test_incidents.py`,
`test_status_and_timeline.py`, `test_action_items_and_responders.py`,
`test_postmortem.py`, `test_end_to_end.py`) plus `TEST_PLAN.md` and
`TEST_REPORT.md` documenting what was verified against SPEC.md/DESIGN.md.
Tests exercise the Flask routes directly (via Flask's test client, wired
up in `conftest.py`/`helpers.py`) against a real SQLite database, not
mocks — there's little to mock in a two-module app.

## Why this architecture

The whole design optimizes for "runs with one command, no external
services, no build step" (a hard SPEC requirement) while still giving a
clean separation of concerns: `app.py` never contains SQL, `db.py` never
knows about HTTP, and every template only ever reads data it's handed —
none of them query the database. That's the entire architecture; there is
no additional service layer, message queue, or background worker because
the product doesn't need one.
