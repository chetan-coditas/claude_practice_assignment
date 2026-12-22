# claude_practice_assignment

Incident Command Board — a localhost incident coordination tool for
engineering teams. See [SPEC.md](SPEC.md) and [DESIGN.md](DESIGN.md).

## Run it

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Then open http://localhost:5000. The SQLite database (`incidents.db`) is
created automatically on first run and persists across restarts.
