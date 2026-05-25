from __future__ import annotations

import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient


def _ensure_app_on_path() -> None:
    root = Path(__file__).resolve().parents[3]
    app_src = root / "backend" / "src"
    if str(app_src) not in sys.path:
        sys.path.insert(0, str(app_src))


_ensure_app_on_path()


@pytest.fixture()
def client():
    from app.main import app
    from app.database.database_engine import get_db

    def _get_db_override():
        yield None

    app.dependency_overrides[get_db] = _get_db_override
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
