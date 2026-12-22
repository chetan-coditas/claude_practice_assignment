"""Action items and responders (SPEC: Action items / People / roles)."""
from helpers import create_incident

import db as db_module


def test_add_action_item(client):
    incident_id = create_incident(client)
    resp = client.post(
        f"/incidents/{incident_id}/action-items",
        data={"description": "Roll back deploy", "owner": "Jane"},
    )
    assert resp.status_code == 302

    items = db_module.list_action_items(incident_id)
    assert len(items) == 1
    assert items[0]["description"] == "Roll back deploy"
    assert items[0]["owner"] == "Jane"
    assert items[0]["status"] == "Open"


def test_add_action_item_blank_description_ignored(client):
    incident_id = create_incident(client)
    client.post(
        f"/incidents/{incident_id}/action-items",
        data={"description": "   ", "owner": "Jane"},
    )
    assert db_module.list_action_items(incident_id) == []


def test_mark_action_item_done(client):
    incident_id = create_incident(client)
    db_module.add_action_item(incident_id, "Patch the firewall", "Sam")
    item_id = db_module.list_action_items(incident_id)[0]["id"]

    resp = client.post(f"/incidents/{incident_id}/action-items/{item_id}/done")
    assert resp.status_code == 302

    item = db_module.list_action_items(incident_id)[0]
    assert item["status"] == "Done"
    assert item["done_at"] is not None


def test_complete_nonexistent_action_item_does_not_error(client):
    incident_id = create_incident(client)
    resp = client.post(f"/incidents/{incident_id}/action-items/999999/done")
    assert resp.status_code == 302


def test_add_responder(client):
    incident_id = create_incident(client)
    resp = client.post(
        f"/incidents/{incident_id}/responders",
        data={"name": "Alex", "role": "Incident Commander"},
    )
    assert resp.status_code == 302

    responders = db_module.list_responders(incident_id)
    assert len(responders) == 1
    assert responders[0]["name"] == "Alex"
    assert responders[0]["role"] == "Incident Commander"


def test_add_responder_blank_name_ignored(client):
    incident_id = create_incident(client)
    client.post(
        f"/incidents/{incident_id}/responders",
        data={"name": "   ", "role": "Comms"},
    )
    assert db_module.list_responders(incident_id) == []
