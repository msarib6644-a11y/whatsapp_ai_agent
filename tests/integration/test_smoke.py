import pytest
pytestmark = pytest.mark.integration
# TEST 1: ROOT API


def test_root_api(client):
    response = client.get("/api")
    assert response.status_code == 200
    assert response.json()["status"] == "running"
# TEST 2: HOME PAGE REDIRECTION


def test_home_redirect(client):
    response = client.get("/")
    assert response.status_code == 303
    assert response.headers["location"] == "/login"
# TEST 3: LOGIN PAGE


def test_login_page(client):
    response = client.get("/login")
    assert response.status_code == 200
    assert "loginForm" in response.text
# TEST 4: PROTECTED DASHBOARD AND LEGACY ROUTE ACCESS


@pytest.mark.parametrize(
    "path",
    [
        "/super-admin",
        "/business-admin",
        "/business-admin/knowledge",
        "/agent",
        "/workspace",
        "/knowledge"
    ]
)
def test_unauthenticated_dashboard_access(client, path):
    response = client.get(path)
    assert response.status_code == 303
    assert response.headers["location"] == "/login"
# TEST 5: WEB SESSION WITHOUT AUTHENTICATION


def test_web_session_requires_token(client):
    response = client.post("/web/session")
    assert response.status_code in (401, 403)
# TEST 6: CLEAR WEB SESSION


def test_clear_web_session(client):
    response = client.delete("/web/session")
    assert response.status_code == 204
