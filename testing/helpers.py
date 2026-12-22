"""Small shared helpers for the test suite."""


def create_incident(client, title="Test incident", severity="SEV1", description=""):
    """POST a valid new-incident form and return the created incident id."""
    resp = client.post(
        "/incidents/new",
        data={"title": title, "severity": severity, "description": description},
    )
    assert resp.status_code == 302
    location = resp.headers["Location"]
    return int(location.rstrip("/").split("/")[-1])
