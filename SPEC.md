# Incident Command Board — SPEC

## Problem

When a production system goes down, an engineer on call needs one place to
coordinate: who's responding, what's broken, what's been communicated, what
actions are pending, and a record of what happened for the postmortem.

## Users

Single user (the on-call engineer) running the app locally during an
incident. No multi-user real-time sync in v1.

## Stack

Python (Flask) + SQLite, runs locally via `flask run` (or `python app.py`) at
`http://localhost:5000`. No external services, no auth — it's a personal,
local tool.

## Core Features

1. **Incident management**
   - Create an incident (title, severity: SEV1/SEV2/SEV3, short description)
   - Set/change status: `Investigating` → `Identified` → `Monitoring` → `Resolved`
   - List all incidents (active ones surfaced first), open an incident's detail page

2. **Timeline / status updates**
   - Post timestamped free-text updates to an incident's timeline
     (e.g. "Rolled back deploy X", "DB CPU spiking")
   - Timeline entries are append-only and shown newest-first
   - Status changes are automatically recorded as timeline entries

3. **Action items**
   - Add an action item to an incident: description, owner (free-text name),
     status (`Open` / `Done`)
   - Mark an action item done
   - Action items for an incident shown on its detail page

4. **People / roles**
   - Attach a simple responder list to an incident: name + role (free-text,
     e.g. "Incident Commander", "Comms")

5. **Postmortem export**
   - From a resolved incident, generate a single Markdown document: title,
     severity, timestamps (started/resolved), full timeline, responders,
     and action items (with status)
   - Downloadable / viewable as plain text — no separate authoring flow

## Out of Scope (v1)

- Multi-user concurrent access, logins, permissions
- Real-time push/sync (websockets, polling for live updates)
- Alerting integrations (PagerDuty, Opsgenie, Slack, email)
- Monitoring/metrics ingestion (no graphs, no auto-detection of outages)
- Mobile app / responsive design polish
- Editing or deleting timeline entries once posted (append-only by design)
- Deployment/hosting beyond localhost
- Search, filtering, or tagging across incidents
- Rich-text or templated postmortems (Markdown export only)

## Success Criteria

- From `localhost:5000`, a user can create an incident, post at least one
  timeline update, add and complete an action item, change status to
  Resolved, and export a postmortem — all without restarting the app or
  losing data (SQLite persists across restarts)
- Every status change and timeline post appears in the incident's timeline,
  in order, with timestamps
- A resolved incident's postmortem export includes all of its timeline
  entries, responders, and action items with no manual re-entry
- The app starts with a single command and requires no external
  configuration (API keys, accounts, network services)
