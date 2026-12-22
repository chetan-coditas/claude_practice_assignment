"""Incident Command Board - Flask app."""
import os

from flask import Flask, render_template, request, redirect, url_for, abort, Response

import db

app = Flask(__name__)


@app.route("/")
def index():
    incidents = db.list_incidents()
    return render_template("index.html", incidents=incidents)


@app.route("/incidents/new", methods=["GET", "POST"])
def new_incident():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        severity = request.form.get("severity", "")
        description = request.form.get("description", "").strip()

        errors = []
        if not title:
            errors.append("Title is required.")
        if severity not in db.SEVERITIES:
            errors.append("Severity must be one of SEV1, SEV2, SEV3.")

        if errors:
            return render_template(
                "new_incident.html", errors=errors, form=request.form
            )

        incident_id = db.create_incident(title, severity, description)
        return redirect(url_for("incident_detail", incident_id=incident_id))

    return render_template("new_incident.html", errors=[], form={})


@app.route("/incidents/<int:incident_id>")
def incident_detail(incident_id):
    incident = db.get_incident(incident_id)
    if incident is None:
        abort(404)
    timeline = db.list_timeline_entries(incident_id)
    action_items = db.list_action_items(incident_id)
    responders = db.list_responders(incident_id)
    return render_template(
        "incident.html",
        incident=incident,
        timeline=timeline,
        action_items=action_items,
        responders=responders,
        statuses=db.STATUSES,
    )


@app.route("/incidents/<int:incident_id>/status", methods=["POST"])
def change_status(incident_id):
    incident = db.get_incident(incident_id)
    if incident is None:
        abort(404)
    new_status = request.form.get("status", "")
    if new_status in db.STATUSES:
        db.update_incident_status(incident_id, new_status)
    return redirect(url_for("incident_detail", incident_id=incident_id))


@app.route("/incidents/<int:incident_id>/timeline", methods=["POST"])
def post_timeline_update(incident_id):
    incident = db.get_incident(incident_id)
    if incident is None:
        abort(404)
    content = request.form.get("content", "").strip()
    if content:
        db.add_timeline_entry(incident_id, content)
    return redirect(url_for("incident_detail", incident_id=incident_id))


@app.route("/incidents/<int:incident_id>/action-items", methods=["POST"])
def add_action_item(incident_id):
    incident = db.get_incident(incident_id)
    if incident is None:
        abort(404)
    description = request.form.get("description", "").strip()
    owner = request.form.get("owner", "").strip()
    if description:
        db.add_action_item(incident_id, description, owner)
    return redirect(url_for("incident_detail", incident_id=incident_id))


@app.route("/incidents/<int:incident_id>/action-items/<int:item_id>/done", methods=["POST"])
def complete_action_item(incident_id, item_id):
    incident = db.get_incident(incident_id)
    if incident is None:
        abort(404)
    db.complete_action_item(incident_id, item_id)
    return redirect(url_for("incident_detail", incident_id=incident_id))


@app.route("/incidents/<int:incident_id>/responders", methods=["POST"])
def add_responder(incident_id):
    incident = db.get_incident(incident_id)
    if incident is None:
        abort(404)
    name = request.form.get("name", "").strip()
    role = request.form.get("role", "").strip()
    if name:
        db.add_responder(incident_id, name, role)
    return redirect(url_for("incident_detail", incident_id=incident_id))


@app.route("/incidents/<int:incident_id>/postmortem")
def postmortem(incident_id):
    incident = db.get_incident(incident_id)
    if incident is None:
        abort(404)
    timeline = db.list_timeline_entries(incident_id)
    action_items = db.list_action_items(incident_id)
    responders = db.list_responders(incident_id)

    lines = [
        f"# Postmortem: {incident['title']}",
        "",
        f"- **Severity:** {incident['severity']}",
        f"- **Status:** {incident['status']}",
        f"- **Started:** {incident['started_at']}",
        f"- **Resolved:** {incident['resolved_at'] or 'Not resolved'}",
        "",
        "## Description",
        "",
        incident["description"] or "_No description provided._",
        "",
        "## Responders",
        "",
    ]
    if responders:
        for r in responders:
            lines.append(f"- {r['name']} — {r['role'] or 'Responder'}")
    else:
        lines.append("_No responders recorded._")

    lines += ["", "## Timeline", ""]
    if timeline:
        for entry in reversed(timeline):  # chronological for the report
            lines.append(f"- `{entry['created_at']}` — {entry['content']}")
    else:
        lines.append("_No timeline entries recorded._")

    lines += ["", "## Action Items", ""]
    if action_items:
        for item in action_items:
            status_mark = "x" if item["status"] == "Done" else " "
            owner = f" (owner: {item['owner']})" if item["owner"] else ""
            lines.append(f"- [{status_mark}] {item['description']}{owner}")
    else:
        lines.append("_No action items recorded._")

    markdown = "\n".join(lines) + "\n"

    if request.args.get("download") == "1":
        return Response(
            markdown,
            mimetype="text/markdown",
            headers={
                "Content-Disposition": f"attachment; filename=postmortem-{incident_id}.md"
            },
        )

    return render_template("postmortem.html", incident=incident, markdown=markdown)


if __name__ == "__main__":
    db.init_db()
    app.run(debug=True, port=int(os.environ.get("PORT", 5000)))
else:
    db.init_db()
