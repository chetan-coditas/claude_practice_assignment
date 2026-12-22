"""Shared pytest fixtures for the Incident Command Board test suite.

Points db.DB_PATH at a fresh temporary SQLite file per test so tests never
touch the project's real incidents.db and never see each other's data.
"""
import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import db as db_module  # noqa: E402


@pytest.fixture
def client(tmp_path, monkeypatch):
    test_db_path = tmp_path / "test_incidents.db"
    monkeypatch.setattr(db_module, "DB_PATH", test_db_path)
    db_module.init_db()

    import app as app_module

    app_module.app.config["TESTING"] = True
    with app_module.app.test_client() as test_client:
        yield test_client
