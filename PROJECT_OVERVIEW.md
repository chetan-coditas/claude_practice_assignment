# Project Overview — Incident Command Board

## Purpose

Incident Command Board is a localhost incident coordination tool for
engineering teams. It gives an on-call engineer a single place to run a
production incident end-to-end: declare it, track who's responding, post a
timestamped timeline of what's happening, manage follow-up action items, and
produce a postmortem once it's resolved — without losing any of that
information between app restarts.

It is a personal, single-user tool. There is no login, no multi-user
real-time sync, and no external integrations (alerting, monitoring, chat) —
see [SPEC.md](SPEC.md) for the full scope and explicit out-of-scope list.

## Who it's for

A single on-call engineer running the app locally during an incident
(`http://localhost:5000`). It is not designed for concurrent multi-user
access.

## Core Features

1. **Incident management** — create an incident with a title, severity
   (`SEV1`/`SEV2`/`SEV3`) and short description; move it through
   `Investigating` → `Identified` → `Monitoring` → `Resolved`; list all
   incidents with active ones surfaced first.
2. **Timeline** — post free-text, timestamped updates to an incident.
   Entries are append-only (never edited or deleted) and shown
   newest-first. Every status change is automatically recorded as a
   timeline entry too, so the timeline is a single ordered record of
   everything that happened.
3. **Action items** — add a follow-up (description + free-text owner),
   mark it done, see open/done items on the incident's detail page.
4. **Responders** — attach a simple list of people and their role on the
   incident (e.g. "Incident Commander", "Comms").
5. **Postmortem export** — for a resolved incident, generate a single
   Markdown document (title, severity, start/resolve timestamps, full
   timeline, responders, action items) on the fly, viewable in the browser
   or downloaded as a `.md` file.

## Tech Stack

| Layer      | Choice                                            |
|------------|----------------------------------------------------|
| Language   | Python 3                                            |
| Web framework | Flask (routing + server-rendered Jinja2 templates) |
| Database   | SQLite, accessed via the stdlib `sqlite3` module (no ORM) |
| Frontend   | Plain server-rendered HTML forms, inline `<style>` — no JavaScript, no build step |
| Run        | `python app.py` or `flask run`, serves on `http://localhost:5000` |

The stack was deliberately kept minimal: one dependency (Flask), no
authentication, no migrations framework, no frontend tooling. SQLite
persists to `incidents.db` in the project root and survives app restarts.
See [DESIGN.md](DESIGN.md) for the data model and route layout, and
[ARCHITECTURE.md](ARCHITECTURE.md) for how the pieces fit together.

## Project layout

```
app.py              Flask app: routes and request handling
db.py               SQLite connection helper + all query functions
schema.sql          CREATE TABLE statements, executed on startup
templates/          Jinja2 HTML templates (index, incident detail, new incident, postmortem)
incidents.db        SQLite database file, created on first run
testing/            Pytest test suite + test plan/report
Product Screenshots/  Screenshots of every app page
Conversation/        Turn-by-turn transcript of the session that built this app
SPEC.md / DESIGN.md  Product spec and technical design
```

## Out of Scope (v1)

Multi-user concurrent access, logins/permissions, real-time sync, alerting
integrations, monitoring/metrics ingestion, mobile/responsive polish,
editing or deleting timeline entries, deployment beyond localhost, search
or filtering across incidents, and rich-text/templated postmortems. See
[SPEC.md](SPEC.md) for the authoritative list.
