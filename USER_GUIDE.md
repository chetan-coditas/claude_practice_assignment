# User Guide — Incident Command Board

A localhost tool for running an incident end-to-end: create it, track who's
responding, post updates, manage follow-up action items, and export a
postmortem once it's resolved. No login, no setup beyond installing Python
dependencies — it runs entirely on your own machine.

## 1. Access the application

### Prerequisites

- Python 3 installed on your machine.
- No external accounts, API keys, or network services are required.

### Steps

1. Open a terminal in the project folder.
2. Create and activate a virtual environment, then install dependencies:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

3. Start the app:

   ```bash
   python app.py
   ```

   (You can also use `flask run` once the virtual environment is active.)

4. Open your browser to **http://localhost:5000**.

The SQLite database (`incidents.db`) is created automatically the first
time you run the app, and everything you enter persists across restarts —
stopping and starting the app again will not lose your data. To stop the
app, go back to the terminal and press `Ctrl+C`.

## 2. Create an incident

1. From the incident list (the home page), click **+ New incident**.
2. Fill in:
   - **Title** — required, e.g. "Checkout API returning 500s".
   - **Severity** — choose `SEV1`, `SEV2`, or `SEV3`.
   - **Description** — optional short free-text summary.
3. Click **Create**. You'll land on the new incident's detail page, and
   it starts in `Investigating` status.

If you leave the title blank or don't pick a severity, the form
re-displays with an error message and keeps what you already typed.

## 3. Work the incident

Everything happens on the incident's detail page
(`http://localhost:5000/incidents/<id>`), which has four sections.

### Update status

Use the **Status** dropdown near the top of the page and click **Update
status**. Status moves through: `Investigating` → `Identified` →
`Monitoring` → `Resolved` (you can set any of these at any time — the app
doesn't enforce a strict order). Every status change is automatically
added to the timeline below, so you never have to log it separately.
Setting status to `Resolved` records the resolve time and unlocks the
**View postmortem** button.

### Add responders

In the **Responders** card, enter a **Name** and (optionally) a **Role**
(e.g. "Incident Commander", "Comms") and click **Add responder**. Added
responders appear in a list above the form and will show up in the
postmortem.

### Track action items

In the **Action items** card:

- Enter a **Description** (required) and optional **Owner**, then click
  **Add action item**. It appears in the list marked `Open`.
- When the work is done, click **Mark done** next to that item. Its text
  gets a strikethrough and its status flips to `Done`.

### Post timeline updates

In the **Timeline** card, type a free-text update (e.g. "Rolled back
deploy X", "DB CPU spiking") into the text box and click **Post update**.
It appears at the top of the timeline list below, newest first, with a
timestamp. Timeline entries — including auto-recorded status changes —
cannot be edited or deleted once posted; this is intentional, so the
timeline is a reliable record of what actually happened.

## 4. Export a postmortem

Once an incident's status is `Resolved`:

1. Click **View postmortem** on the incident detail page.
2. You'll see a single Markdown document containing the title, severity,
   start/resolve timestamps, description, the full responder list, the
   complete timeline (oldest to newest), and all action items with their
   status.
3. To save it as a file instead of just viewing it, open
   `http://localhost:5000/incidents/<id>/postmortem?download=1` (or add
   `?download=1` to the postmortem URL) — your browser will download it as
   `postmortem-<id>.md`.

The postmortem is generated fresh from the database every time you view
it, so it always reflects the latest timeline, responders, and action
items — there's nothing separate to keep up to date.

## 5. Return to the incident list

Click **Incident Command Board** in the top bar (or **← All incidents**
on a detail page) to go back to the list of all incidents. Unresolved
incidents are shown before resolved ones, each with its severity badge,
current status, and start time.

## Tips

- You can have as many incidents open at once as you like; the list page
  shows them all.
- Nothing here talks to the network beyond your own browser and
  localhost — it's safe to use for practice or internal drills without
  any real incident-management system being affected.
- If you restart the app, your data is still there — `incidents.db` lives
  in the project folder.
