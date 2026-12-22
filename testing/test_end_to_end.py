"""End-to-end flow matching SPEC's success criteria, exercised through the
real routes in one pass, with no shortcuts through db.py helper functions."""
import db as db_module


def test_full_incident_lifecycle(client):
    # 1. Create an incident.
    resp = client.post(
        "/incidents/new",
        data={
            "title": "Payments API returning 500s",
            "severity": "SEV1",
            "description": "Spike in 5xx on /charge",
        },
    )
    assert resp.status_code == 302
    incident_id = int(resp.headers["Location"].rstrip("/").split("/")[-1])

    # 2. Attach responders.
    client.post(
        f"/incidents/{incident_id}/responders",
        data={"name": "Priya", "role": "Incident Commander"},
    )
    client.post(
        f"/incidents/{incident_id}/responders", data={"name": "Theo", "role": "Comms"}
    )

    # 3. Post at least one timeline update.
    client.post(
        f"/incidents/{incident_id}/timeline",
        data={"content": "Confirmed via logs: bad deploy at 10:42"},
    )

    # 4. Move through statuses; each change lands in the timeline.
    client.post(f"/incidents/{incident_id}/status", data={"status": "Identified"})
    client.post(
        f"/incidents/{incident_id}/timeline", data={"content": "Rolling back deploy"}
    )
    client.post(f"/incidents/{incident_id}/status", data={"status": "Monitoring"})

    # 5. Add and complete an action item.
    client.post(
        f"/incidents/{incident_id}/action-items",
        data={"description": "Add deploy health gate", "owner": "Priya"},
    )
    item_id = db_module.list_action_items(incident_id)[0]["id"]
    client.post(f"/incidents/{incident_id}/action-items/{item_id}/done")

    # 6. Resolve.
    client.post(f"/incidents/{incident_id}/status", data={"status": "Resolved"})

    # Detail page reflects final state.
    detail = client.get(f"/incidents/{incident_id}").data.decode()
    assert "Resolved" in detail
    assert "View postmortem" in detail

    incident = db_module.get_incident(incident_id)
    assert incident["status"] == "Resolved"
    assert incident["resolved_at"] is not None

    timeline = db_module.list_timeline_entries(incident_id)
    # 2 free-text updates + 3 status changes (Identified, Monitoring, Resolved)
    assert len(timeline) == 5

    # 7. Export the postmortem — everything shows up, no manual re-entry.
    postmortem = client.get(f"/incidents/{incident_id}/postmortem").data.decode()
    assert "Payments API returning 500s" in postmortem
    assert "SEV1" in postmortem
    assert "Priya" in postmortem and "Incident Commander" in postmortem
    assert "Theo" in postmortem and "Comms" in postmortem
    assert "Confirmed via logs: bad deploy at 10:42" in postmortem
    assert "Rolling back deploy" in postmortem
    assert "Status changed to Identified" in postmortem
    assert "Status changed to Monitoring" in postmortem
    assert "Status changed to Resolved" in postmortem
    assert "[x] Add deploy health gate" in postmortem

    # 8. Data survives a brand-new connection to the same (file-backed) DB —
    # stands in for "survives an app restart" since nothing is cached
    # in-process.
    with db_module.get_connection() as fresh_conn:
        row = fresh_conn.execute(
            "SELECT title, status FROM incidents WHERE id = ?", (incident_id,)
        ).fetchone()
        assert row["title"] == "Payments API returning 500s"
        assert row["status"] == "Resolved"
