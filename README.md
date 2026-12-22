# claude_practice_assignment

Incident Command Board — a localhost incident coordination tool for
engineering teams. Create an incident, post timeline updates, track
action items and responders, then export a postmortem once it's
resolved.

## Run it

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Then open http://localhost:5000. The SQLite database (`incidents.db`) is
created automatically on first run and persists across restarts. For
step-by-step usage instructions, see [USER_GUIDE.md](USER_GUIDE.md).

## Documentation

| Doc | Covers |
|---|---|
| [SPEC.md](SPEC.md) | Product spec: core features, out of scope, success criteria |
| [DESIGN.md](DESIGN.md) | Technical design: data model, stack choice, routes, file layout |
| [PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md) | Application purpose, features, and tech stack |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Components, data model, and request flow |
| [USER_GUIDE.md](USER_GUIDE.md) | How to access and use the app, step by step |
| [testing/TEST_PLAN.md](testing/TEST_PLAN.md) / [testing/TEST_REPORT.md](testing/TEST_REPORT.md) | QA test strategy and results against SPEC.md/DESIGN.md |

## Other project folders

- [`Product Screenshots/`](Product%20Screenshots/) — screenshots of every app page.
- [`Conversation/`](Conversation/) — turn-by-turn narrative transcript of the session that built this app.
- [`Session Transcript/`](Session%20Transcript/) — full raw session exports (conversation + metadata) for traceability.
