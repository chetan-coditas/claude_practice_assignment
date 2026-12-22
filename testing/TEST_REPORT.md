# Incident Command Board — Test Report

QA validation of the app in [`../app.py`](../app.py) / [`../db.py`](../db.py)
against [`../SPEC.md`](../SPEC.md) and [`../DESIGN.md`](../DESIGN.md). See
[`TEST_PLAN.md`](TEST_PLAN.md) for the test plan this report executes.

## Summary

| | |
|---|---|
| Core user flows validated | 9 (see Test Plan) |
| Automated test cases | 25 |
| Automated result | **25/25 passing** |
| Manual browser smoke test | Full lifecycle, pass |
| Application bugs found | **0** |
| Test-suite bugs found & fixed | 1 |
| Remaining issues | 1 minor observation (no fix required) |

The app meets every success criterion in SPEC.md: an incident can be
created, receive a timeline update, get an action item added and
completed, be marked Resolved, and export a complete postmortem — all in
one pass, with no manual re-entry and no restart of the app.

## How it was tested

1. **Automated**: `pytest` against Flask's `app.test_client()`, with
   `db.DB_PATH` pointed at a fresh temporary SQLite file per test (see
   [`conftest.py`](conftest.py)), so every test is isolated and the
   project's real `incidents.db` is never touched. 25 test cases across
   5 files, covering every route and the full SPEC success-criterion flow
   end-to-end.
2. **Manual**: started the real dev server (`.claude/launch.json` →
   `incident-board`) and drove the actual UI in a browser through the full
   lifecycle — create incident → add responder → add action item → post
   timeline update → mark action item done → change status through to
   Resolved → view postmortem — to confirm the templates render correctly
   and match what the automated tests assert against `app.test_client()`.
   The one incident created during this manual pass was removed from the
   local `incidents.db` afterward so it doesn't show up as leftover test
   data; this doesn't affect the repo (`incidents.db` is gitignored).

Run it yourself:

```bash
cd "claude_practice_assignment"
source .venv/bin/activate
pip install -r requirements.txt
pip install -r testing/requirements-test.txt
pytest testing/ -v
```

## Results by test case

| # | Case | Result |
|---|------|--------|
| 1 | Empty incident list shows "no incidents" message | ✅ Pass |
| 2 | Valid incident creation redirects to detail page | ✅ Pass |
| 3 | Missing title rejected, no row created | ✅ Pass |
| 4 | Invalid/missing severity rejected | ✅ Pass |
| 5 | Non-resolved incidents sort before resolved ones | ✅ Pass |
| 6 | Unknown incident id → 404 | ✅ Pass |
| 7 | Valid status change persists | ✅ Pass |
| 8 | Status change recorded as a timeline entry | ✅ Pass |
| 9 | Transition to Resolved sets `resolved_at` | ✅ Pass |
| 10 | Invalid status value ignored, no crash | ✅ Pass |
| 11 | Timeline update posts and persists | ✅ Pass |
| 12 | Blank/whitespace timeline update ignored | ✅ Pass |
| 13 | Timeline renders newest-first | ✅ Pass (after test fix, see Bugs) |
| 14 | Add action item (description + owner) | ✅ Pass |
| 15 | Blank action item description ignored | ✅ Pass |
| 16 | Mark action item done sets status + `done_at` | ✅ Pass |
| 17 | Completing a nonexistent action item id doesn't error | ✅ Pass |
| 18 | Add responder (name + role) | ✅ Pass |
| 19 | Blank responder name ignored | ✅ Pass |
| 20 | Postmortem includes severity, timestamps, timeline, responders, action items | ✅ Pass |
| 21 | Postmortem `?download=1` returns `text/markdown` + attachment header | ✅ Pass |
| 22 | Postmortem timeline is chronological (vs. newest-first on detail page) | ✅ Pass |
| 23 | Full SPEC success-criterion flow end-to-end | ✅ Pass |
| 24 | Data persists via a fresh DB connection (file-backed, not in-memory) | ✅ Pass |
| 25 (manual) | Full lifecycle driven through the real browser UI | ✅ Pass |

## Bugs found and fixed

### 1. False failure in `test_timeline_renders_newest_first` (test bug, not an app bug)

- **Symptom**: the test asserted `page.index("third") < page.index("second")
  < page.index("first")` against the raw rendered HTML, and failed.
- **Root cause**: the page's `<style>` block defines a CSS class
  `button.secondary`, which contains `"second"` as a substring. That
  earlier, unrelated match made the plain-text search unreliable — the
  app's actual timeline ordering was correct the whole time.
- **Fix**: scoped the search to the rendered timeline feed itself (the
  HTML after the `id="content"` textarea), so the assertion only looks at
  the three timeline `<li>` entries.
  See [`test_status_and_timeline.py`](test_status_and_timeline.py).
- **Verification**: re-ran the full suite — 25/25 passing.

No defects were found in `app.py`, `db.py`, `schema.sql`, or the templates.
Both the automated suite (isolated, temporary SQLite file) and a manual
pass through the real dev server (`incidents.db`) produced identical,
correct behavior for every flow in the test plan.

## Remaining issues / observations

- **Minor, informational — postmortem accessible before resolution**:
  `GET /incidents/<id>/postmortem` renders successfully for an incident
  that hasn't been resolved yet (it shows "Resolved: Not resolved"); the
  detail page's "View postmortem" button is only shown once a status is
  `Resolved`, but the URL itself isn't gated. SPEC.md's wording ("From a
  resolved incident, generate...") describes the trigger rather than a
  hard restriction, and nothing breaks — this is left as-is, flagged here
  for product/design awareness rather than filed as a fix.
- **Minor, cosmetic — unstyled status badges**: `base.html` only defines a
  `.status-Resolved` CSS override; `Investigating` / `Identified` /
  `Monitoring` fall back to the generic gray `.status` style. Purely
  visual, no functional impact, not changed.
- Out of scope per SPEC ("Out of Scope (v1)") and therefore not tested:
  multi-user concurrency, real-time sync, alerting integrations, mobile
  responsiveness, and editing/deleting timeline entries.
