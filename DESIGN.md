# Incident Command Board — DESIGN

Companion to [SPEC.md](SPEC.md). Covers the data model, stack choice, and
file layout needed to build the app.

## Stack

SPEC.md already decides this: **Python (Flask) + SQLite**, run locally with
`flask run` or `python app.py`. To keep it fast to build and dependency-light:

- **Flask** — routing + server-rendered HTML via its built-in Jinja2
  templating. No frontend framework, no build step.
- **SQLite via the `sqlite3` stdlib module** — no ORM. The schema is small
  (4 tables, simple relationships), so raw SQL in a couple of helper
  functions is less code and less to learn than wiring up SQLAlchemy, and it
  keeps the only dependency as Flask itself.
- **Plain forms + full-page POSTs** — every write (create incident, post
  timeline update, add/complete action item, change status, add responder)
  is a standard HTML `<form>` submit followed by a redirect. No JS required
  for v1; matches "no real-time sync" and "no polish" being out of scope.
- **No auth, no migrations framework** — a single `schema.sql` run once at
  startup (`CREATE TABLE IF NOT EXISTS ...`) is enough for a single-user
  local tool.

This gives: `pip install flask`, then `flask run` — nothing else to
configure, matching the success criterion that the app starts with one
command.

## Data Model

Four tables, all owned by `incidents`. SQLite types shown; booleans/enums are
stored as `TEXT` with app-level validation (SQLite has no native enum).

```
incidents
├── timeline_entries   (N, append-only)
├── action_items       (N)
└── responders         (N)
```

### `incidents`

| Column        | Type    | Notes                                              |
|---------------|---------|-----------------------------------------------------|
| id            | INTEGER | PK, autoincrement                                  |
| title         | TEXT    | required                                            |
| severity      | TEXT    | `SEV1` \| `SEV2` \| `SEV3`                          |
| description   | TEXT    | short free-text, may be empty                      |
| status        | TEXT    | `Investigating` \| `Identified` \| `Monitoring` \| `Resolved`; default `Investigating` |
| started_at    | TEXT    | ISO8601 timestamp, set at creation                 |
| resolved_at   | TEXT    | ISO8601 timestamp, nullable; set when status → `Resolved` |

### `timeline_entries`

Append-only; never updated or deleted once inserted (per SPEC's out-of-scope
note). Covers both free-text updates and auto-recorded status changes with
one table and a `kind` discriminator, so the detail page renders one
newest-first feed without a UNION.

| Column       | Type    | Notes                                        |
|--------------|---------|-----------------------------------------------|
| id           | INTEGER | PK, autoincrement                            |
| incident_id  | INTEGER | FK → `incidents.id`                          |
| created_at   | TEXT    | ISO8601 timestamp                            |
| kind         | TEXT    | `update` \| `status_change`                  |
| content      | TEXT    | the free-text update, or `"Status changed to <X>"` for status_change entries |

### `action_items`

| Column       | Type    | Notes                                   |
|--------------|---------|-------------------------------------------|
| id           | INTEGER | PK, autoincrement                        |
| incident_id  | INTEGER | FK → `incidents.id`                      |
| description  | TEXT    | required                                  |
| owner        | TEXT    | free-text name                            |
| status       | TEXT    | `Open` \| `Done`; default `Open`          |
| created_at   | TEXT    | ISO8601 timestamp                        |
| done_at      | TEXT    | ISO8601 timestamp, nullable                |

### `responders`

| Column       | Type    | Notes                        |
|--------------|---------|------------------------------|
| id           | INTEGER | PK, autoincrement            |
| incident_id  | INTEGER | FK → `incidents.id`          |
| name         | TEXT    | free-text                    |
| role         | TEXT    | free-text, e.g. "Incident Commander" |

All four FKs use `ON DELETE CASCADE` (SQLite: `PRAGMA foreign_keys = ON`
must be set per-connection) — incident deletion isn't a v1 feature, but it
keeps the schema consistent if added later.

### Why this shape

- **One timeline table, not two.** Status changes are just timeline entries
  with `kind='status_change'`, written in the same transaction as the
  `incidents.status` update. This directly satisfies "status changes are
  automatically recorded as timeline entries" without the detail page having
  to merge two queries in timestamp order.
- **No `users` table.** Responders and action-item owners are free-text per
  SPEC ("no auth", "no multi-user") — storing them as plain strings on the
  row avoids a needless join for a single-user tool.
- **Postmortem export is a read, not a stored document.** `GET
  /incidents/<id>/postmortem` renders Markdown from the four tables at
  request time (title, severity, started_at/resolved_at, full timeline,
  responders, action items). No export table — nothing to keep in sync.

## Routes (sketch)

| Route                                      | Method | Purpose                          |
|---------------------------------------------|--------|-----------------------------------|
| `/`                                         | GET    | List incidents, active ones first |
| `/incidents/new`                            | GET/POST | Create incident                 |
| `/incidents/<id>`                           | GET    | Detail page: timeline, action items, responders |
| `/incidents/<id>/status`                    | POST   | Change status → updates `incidents.status` + inserts timeline entry |
| `/incidents/<id>/timeline`                   | POST   | Post a free-text timeline update |
| `/incidents/<id>/action-items`              | POST   | Add an action item               |
| `/incidents/<id>/action-items/<item_id>/done` | POST | Mark action item done           |
| `/incidents/<id>/responders`                | POST   | Add a responder                  |
| `/incidents/<id>/postmortem`                | GET    | Render Markdown postmortem (resolved incidents) |

## File Layout

```
app.py              # Flask app, routes
db.py               # sqlite3 connection helper + query functions
schema.sql          # CREATE TABLE statements, run on startup
templates/
  index.html        # incident list
  incident.html     # incident detail (timeline, action items, responders, status form)
  new_incident.html # create form
  postmortem.html   # Markdown rendered as plain text (or served as .md download)
incidents.db        # SQLite file, created on first run (gitignored)
```
