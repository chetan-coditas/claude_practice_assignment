# Incident Command Board — Test Plan

Scope: validate the Flask + SQLite app in [`../app.py`](../app.py) /
[`../db.py`](../db.py) against [`../SPEC.md`](../SPEC.md) and
[`../DESIGN.md`](../DESIGN.md).

## Core user flows

1. **Create an incident** — title, severity, description; validation on
   required fields.
2. **List incidents** — active (non-resolved) incidents surfaced before
   resolved ones.
3. **View incident detail** — shows status, timeline, action items,
   responders.
4. **Change status** — `Investigating → Identified → Monitoring → Resolved`;
   each change is auto-recorded as a timeline entry; `resolved_at` is set
   only on transition to `Resolved`.
5. **Post timeline updates** — free-text, append-only, newest-first.
6. **Manage action items** — add (description + owner), mark done.
7. **Manage responders** — add name + role.
8. **Export postmortem** — Markdown view and `.md` download for a resolved
   incident, containing severity, timestamps, full timeline, responders,
   and action items.
9. **End-to-end flow** — the SPEC success criterion: create → timeline
   update → action item → complete it → resolve → export postmortem, with
   no data loss.

## Test approach

- **Functional tests**: each route/behavior in isolation (validation,
  correct status codes, correct persisted state).
- **Integration tests**: multi-step flows across routes against one shared
  SQLite file, verifying data flows correctly end-to-end (DB → route →
  template → DB again), matching how the app is actually used.
- Tests run via `pytest` against Flask's `app.test_client()`, with
  `db.DB_PATH` pointed at a fresh temporary SQLite file per test
  (`conftest.py`), so tests never touch the project's real `incidents.db`
  and don't interfere with each other.
- Out of scope for automated coverage (per SPEC's "Out of Scope" section
  and the nature of a localhost-only tool): multi-user concurrency, real
  browser/JS behavior (none shipped), restart persistence is inferred from
  file-backed SQLite rather than literally restarting the process.

## Test cases

| # | Area | Case | Type |
|---|------|------|------|
| 1 | Incident list | Empty state renders "no incidents" message | Functional |
| 2 | Incident create | Valid submission creates incident, redirects to detail | Functional |
| 3 | Incident create | Missing title rejected with error, no row created | Functional |
| 4 | Incident create | Invalid/missing severity rejected with error | Functional |
| 5 | Incident list | Non-resolved incidents sort before resolved ones | Functional |
| 6 | Incident detail | Unknown incident id returns 404 | Functional |
| 7 | Status change | Valid status update persists and redirects | Functional |
| 8 | Status change | Status change is recorded as a timeline entry | Functional |
| 9 | Status change | Transition to `Resolved` sets `resolved_at` | Functional |
| 10 | Status change | Invalid status value is ignored (no crash, no change) | Functional |
| 11 | Timeline | Posting an update appends a timeline entry | Functional |
| 12 | Timeline | Empty/whitespace-only update is ignored | Functional |
| 13 | Timeline | Entries render newest-first regardless of insert order | Functional |
| 14 | Action items | Add action item with description + owner | Functional |
| 15 | Action items | Empty description is ignored | Functional |
| 16 | Action items | Marking an item done sets status + `done_at` | Functional |
| 17 | Action items | Completing a nonexistent item id doesn't error | Functional |
| 18 | Responders | Add responder with name + role | Functional |
| 19 | Responders | Empty name is ignored | Functional |
| 20 | Postmortem | Rendered page includes severity, timestamps, timeline, responders, action items | Integration |
| 21 | Postmortem | `?download=1` returns `text/markdown` with attachment header | Integration |
| 22 | Postmortem | Timeline is chronological (oldest-first) in the export, vs. newest-first on the detail page | Integration |
| 23 | End-to-end | Full SPEC success-criterion flow across all routes, verified via postmortem export | Integration |
| 24 | Persistence | Data survives a fresh DB connection (file-backed, not in-memory) | Integration |

## Execution

```bash
cd "claude_practice_assignment"
source .venv/bin/activate
pytest testing/ -v
```

Results, bugs found, fixes applied, and any remaining issues are recorded
in [`TEST_REPORT.md`](TEST_REPORT.md).
