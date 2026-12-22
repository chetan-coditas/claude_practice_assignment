"""Incident creation and listing (SPEC: Incident management)."""
from helpers import create_incident

import db as db_module


def test_index_empty_state(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert b"No incidents yet" in resp.data


def test_create_incident_valid(client):
    incident_id = create_incident(
        client, title="DB CPU spike", severity="SEV2", description="High CPU on primary"
    )
    resp = client.get(f"/incidents/{incident_id}")
    assert resp.status_code == 200
    assert b"DB CPU spike" in resp.data
    assert b"SEV2" in resp.data
    assert b"Investigating" in resp.data  # default status

    incident = db_module.get_incident(incident_id)
    assert incident["status"] == "Investigating"
    assert incident["resolved_at"] is None


def test_create_incident_missing_title_rejected(client):
    resp = client.post(
        "/incidents/new",
        data={"title": "", "severity": "SEV1", "description": ""},
    )
    assert resp.status_code == 200  # re-renders form, no redirect
    assert b"Title is required" in resp.data
    assert db_module.list_incidents() == []


def test_create_incident_invalid_severity_rejected(client):
    resp = client.post(
        "/incidents/new",
        data={"title": "Something broke", "severity": "SEV9", "description": ""},
    )
    assert resp.status_code == 200
    assert b"Severity must be one of" in resp.data
    assert db_module.list_incidents() == []


def test_list_surfaces_active_before_resolved(client):
    old_active = create_incident(client, title="Old still active")
    new_resolved = create_incident(client, title="New but resolved")
    newest_active = create_incident(client, title="Newest active")

    # Force a deterministic creation order independent of same-second ties.
    with db_module.get_connection() as conn:
        conn.execute(
            "UPDATE incidents SET started_at = '2026-01-01T00:00:00+00:00' WHERE id = ?",
            (old_active,),
        )
        conn.execute(
            "UPDATE incidents SET started_at = '2026-01-02T00:00:00+00:00' WHERE id = ?",
            (new_resolved,),
        )
        conn.execute(
            "UPDATE incidents SET started_at = '2026-01-03T00:00:00+00:00' WHERE id = ?",
            (newest_active,),
        )

    db_module.update_incident_status(new_resolved, "Resolved")

    incidents = db_module.list_incidents()
    ids_in_order = [row["id"] for row in incidents]

    assert ids_in_order == [newest_active, old_active, new_resolved]


def test_incident_detail_404_for_unknown_id(client):
    resp = client.get("/incidents/999999")
    assert resp.status_code == 404
