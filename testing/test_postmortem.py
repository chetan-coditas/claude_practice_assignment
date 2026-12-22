"""Postmortem export (SPEC: Postmortem export)."""
from helpers import create_incident

import db as db_module


def _build_resolved_incident(client):
    incident_id = create_incident(
        client, title="Checkout outage", severity="SEV1", description="Checkout 500s"
    )
    db_module.add_responder(incident_id, "Alex", "Incident Commander")
    db_module.add_responder(incident_id, "Sam", "Comms")
    db_module.add_action_item(incident_id, "Roll back deploy", "Alex")
    item_id = db_module.list_action_items(incident_id)[0]["id"]
    db_module.complete_action_item(incident_id, item_id)
    db_module.add_action_item(incident_id, "Write customer update", "Sam")
    client.post(f"/incidents/{incident_id}/timeline", data={"content": "DB CPU spiking"})
    client.post(f"/incidents/{incident_id}/status", data={"status": "Identified"})
    client.post(
        f"/incidents/{incident_id}/timeline", data={"content": "Rolled back deploy X"}
    )
    client.post(f"/incidents/{incident_id}/status", data={"status": "Resolved"})
    return incident_id


def test_postmortem_page_includes_all_sections(client):
    incident_id = _build_resolved_incident(client)
    resp = client.get(f"/incidents/{incident_id}/postmortem")
    assert resp.status_code == 200
    page = resp.data.decode()

    assert "Checkout outage" in page
    assert "SEV1" in page
    assert "Resolved" in page
    assert "Alex" in page and "Incident Commander" in page
    assert "Sam" in page and "Comms" in page
    assert "DB CPU spiking" in page
    assert "Rolled back deploy X" in page
    assert "Status changed to Identified" in page
    assert "Status changed to Resolved" in page
    assert "Roll back deploy" in page
    assert "Write customer update" in page
    assert "[x] Roll back deploy" in page
    assert "[ ] Write customer update" in page


def test_postmortem_download_headers(client):
    incident_id = _build_resolved_incident(client)
    resp = client.get(f"/incidents/{incident_id}/postmortem?download=1")
    assert resp.status_code == 200
    assert resp.mimetype == "text/markdown"
    assert f"postmortem-{incident_id}.md" in resp.headers["Content-Disposition"]


def test_postmortem_timeline_is_chronological_not_newest_first(client):
    incident_id = _build_resolved_incident(client)
    resp = client.get(f"/incidents/{incident_id}/postmortem")
    page = resp.data.decode()

    # Oldest event first in the export (vs. newest-first on the detail page).
    assert page.index("DB CPU spiking") < page.index("Status changed to Identified")
    assert page.index("Status changed to Identified") < page.index(
        "Rolled back deploy X"
    )
    assert page.index("Rolled back deploy X") < page.index("Status changed to Resolved")


def test_postmortem_404_for_unknown_incident(client):
    resp = client.get("/incidents/999999/postmortem")
    assert resp.status_code == 404
