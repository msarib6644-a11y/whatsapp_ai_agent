import pytest
from fastapi.testclient import TestClient
from app.main import app
# REUSABLE API TEST CLIENT


@pytest.fixture
def client():
    with TestClient(
        app,
        base_url="https://testserver",
        follow_redirects=False
    ) as test_client:
        yield test_client
