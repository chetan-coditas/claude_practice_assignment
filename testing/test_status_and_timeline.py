"""Status changes and the timeline feed (SPEC: Timeline / status updates)."""
from helpers import create_incident

import db as db_module


def test_valid_status_change_persists(client):
    incident_id = create_incident(client)
    resp = client.post(f"/incidents/{incident_id}/status", data={"status": "Identified"})
    assert resp.status_code == 302

    incident = db_module.get_incident(incident_id)
    assert incident["status"] == "Identified"


def test_status_change_recorded_in_timeline(client):
    incident_id = create_incident(client)
    client.post(f"/incidents/{incident_id}/status", data={"status": "Identified"})

    timeline = db_module.list_timeline_entries(incident_id)
    assert len(timeline) == 1
    assert timeline[0]["kind"] == "status_change"
    assert timeline[0]["content"] == "Status changed to Identified"


def test_resolving_sets_resolved_at(client):
    incident_id = create_incident(client)
    assert db_module.get_incident(incident_id)["resolved_at"] is None

    client.post(f"/incidents/{incident_id}/status", data={"status": "Resolved"})

    incident = db_module.get_incident(incident_id)
    assert incident["status"] == "Resolved"
    assert incident["resolved_at"] is not None


def test_invalid_status_value_is_ignored(client):
    incident_id = create_incident(client)
    resp = client.post(f"/incidents/{incident_id}/status", data={"status": "OnFire"})
    assert resp.status_code == 302

    incident = db_module.get_incident(incident_id)
    assert incident["status"] == "Investigating"
    assert db_module.list_timeline_entries(incident_id) == []


def test_status_change_on_unknown_incident_404s(client):
    resp = client.post("/incidents/999999/status", data={"status": "Resolved"})
    assert resp.status_code == 404


def test_post_timeline_update(client):
    incident_id = create_incident(client)
    resp = client.post(
        f"/incidents/{incident_id}/timeline", data={"content": "Rolled back deploy X"}
    )
    assert resp.status_code == 302

    timeline = db_module.list_timeline_entries(incident_id)
    assert len(timeline) == 1
    assert timeline[0]["kind"] == "update"
    assert timeline[0]["content"] == "Rolled back deploy X"


def test_blank_timeline_update_is_ignored(client):
    incident_id = create_incident(client)
    client.post(f"/incidents/{incident_id}/timeline", data={"content": "   "})
    assert db_module.list_timeline_entries(incident_id) == []


def test_timeline_renders_newest_first(client):
    incident_id = create_incident(client)
    with db_module.get_connection() as conn:
        conn.execute(
            "INSERT INTO timeline_entries (incident_id, created_at, kind, content) "
            "VALUES (?, '2026-01-01T00:00:00+00:00', 'update', 'first')",
            (incident_id,),
        )
        conn.execute(
            "INSERT INTO timeline_entries (incident_id, created_at, kind, content) "
            "VALUES (?, '2026-01-02T00:00:00+00:00', 'update', 'second')",
            (incident_id,),
        )
        conn.execute(
            "INSERT INTO timeline_entries (incident_id, created_at, kind, content) "
            "VALUES (?, '2026-01-03T00:00:00+00:00', 'update', 'third')",
            (incident_id,),
        )

    timeline = db_module.list_timeline_entries(incident_id)
    contents_in_order = [entry["content"] for entry in timeline]
    assert contents_in_order == ["third", "second", "first"]

    resp = client.get(f"/incidents/{incident_id}")
    page = resp.data.decode()
    # Scope the search to the rendered timeline feed itself: "second" is
    # also a substring of the unrelated CSS class "button.secondary" earlier
    # on the page, so searching the whole page would give a false result.
    timeline_section = page.split('id="content"')[1]
    assert (
        timeline_section.index("third")
        < timeline_section.index("second")
        < timeline_section.index("first")
    )
