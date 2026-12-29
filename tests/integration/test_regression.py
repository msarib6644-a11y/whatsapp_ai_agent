import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool
from app.main import app
from app.db.base import Base
from app.db.session import get_db
from app.models import Tenant, User, Business, KnowledgeSource
from app.core.security import hash_password
pytestmark = pytest.mark.integration
PASSWORD = "TestPassword123!"
# 1. ISOLATED TEST DATABASE


@pytest.fixture
def isolated_client(client, monkeypatch):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )
    try:
        Base.metadata.create_all(engine)
        with Session(engine) as db:
            db.add_all([
                Tenant(
                    id=1,
                    name="Business One",
                    slug="business-one"
                ),
                Tenant(
                    id=2,
                    name="Business Two",
                    slug="business-two"
                )
            ])
            db.flush()
            password_hash = hash_password(PASSWORD)
            accounts = [
                (1, None, "platform_admin", "owner@example.com"),
                (2, 1, "business_admin", "admin1@example.com"),
                (3, 2, "business_admin", "admin2@example.com"),
                (4, 1, "agent", "agent1@example.com"),
                (5, 2, "agent", "agent2@example.com")
            ]
            for user_id, tenant_id, role, email in accounts:
                db.add(User(
                    id=user_id,
                    tenant_id=tenant_id,
                    role=role,
                    full_name=email.split("@")[0],
                    email=email,
                    hashed_password=password_hash,
                    is_active=True
                ))
            db.commit()
        def override_get_db():
            with Session(engine) as db:
                yield db
        monkeypatch.setitem(
            app.dependency_overrides,
            get_db,
            override_get_db
        )
        yield client
    finally:
        engine.dispose()
# 2. REUSABLE LOGIN HELPER


def login_headers(client, email):
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": email,
            "password": PASSWORD
        }
    )
    assert response.status_code == 200
    return {
        "Authorization": f"Bearer {response.json()['access_token']}"
    }
# 3. ROLE-BASED LOGIN AND REDIRECTION


@pytest.mark.parametrize("email,destination", [
    ("owner@example.com", "/super-admin"),
    ("admin1@example.com", "/business-admin"),
    ("agent1@example.com", "/agent")
])
def test_role_login_and_redirect(
    isolated_client, email, destination
):
    headers = login_headers(isolated_client, email)
    response = isolated_client.post(
        "/web/session",
        headers=headers
    )
    assert response.status_code == 200
    assert response.json()["redirect_url"] == destination
    assert isolated_client.get(destination).status_code == 200
    legacy = isolated_client.get("/workspace")
    assert legacy.status_code == 303
    assert legacy.headers["location"] == destination
    knowledge = isolated_client.get("/knowledge")
    assert knowledge.status_code == 303
    expected = (
        "/business-admin/knowledge"
        if destination == "/business-admin"
        else destination
    )
    assert knowledge.headers["location"] == expected
    wrong_page = (
        "/business-admin"
        if destination == "/super-admin"
        else "/super-admin"
    )
    denied = isolated_client.get(wrong_page)
    assert denied.status_code == 303
    assert denied.headers["location"] == destination
    assert isolated_client.delete("/web/session").status_code == 204
    assert isolated_client.get(destination).status_code == 303
# 4. INVALID PASSWORD TEST


def test_invalid_password(isolated_client):
    response = isolated_client.post(
        "/api/v1/auth/login",
        json={
            "email": "admin1@example.com",
            "password": "WrongPassword123!"
        }
    )
    assert response.status_code == 401
# 5. API ROLE RESTRICTIONS


@pytest.mark.parametrize("email,path", [
    ("owner@example.com", "/api/v1/business-admin/dashboard"),
    ("admin1@example.com", "/api/v1/super-admin/dashboard"),
    ("agent1@example.com", "/api/v1/business-admin/knowledge-sources"),
    ("agent1@example.com", "/api/v1/super-admin/dashboard")
])
def test_api_role_restrictions(
    isolated_client, email, path
):
    headers = login_headers(isolated_client, email)
    response = isolated_client.get(
        path,
        headers=headers
    )
    assert response.status_code == 403
# 6. KNOWLEDGE BASE TENANT ISOLATION


def test_knowledge_tenant_isolation(isolated_client):
    base = "/api/v1/business-admin/knowledge-sources"
    admin1 = login_headers(
        isolated_client, "admin1@example.com"
    )
    admin2 = login_headers(
        isolated_client, "admin2@example.com"
    )
    faq = {
        "question": "What are your business hours?",
        "answer": "Monday to Friday."
    }
    first = isolated_client.post(
        base + "/faqs",
        json=faq,
        headers=admin1
    )
    second = isolated_client.post(
        base + "/faqs",
        json=faq,
        headers=admin2
    )
    assert first.status_code == second.status_code == 201
    own_id = first.json()["id"]
    other_id = second.json()["id"]
    response = isolated_client.get(
        base,
        headers=admin1
    )
    assert response.status_code == 200
    assert [
        item["id"] for item in response.json()
    ] == [own_id]
    assert isolated_client.get(
        f"{base}/{own_id}",
        headers=admin1
    ).status_code == 200
    assert isolated_client.get(
        f"{base}/{other_id}",
        headers=admin1
    ).status_code == 404
    assert isolated_client.delete(
        f"{base}/{other_id}",
        headers=admin1
    ).status_code == 404
    assert isolated_client.get(
        f"{base}/{other_id}",
        headers=admin2
    ).status_code == 200
    assert isolated_client.delete(
        f"{base}/{own_id}",
        headers=admin1
    ).status_code == 200
    assert isolated_client.get(
        f"{base}/{own_id}",
        headers=admin1
    ).status_code == 404
# 7. SUPPORT AGENT TENANT ISOLATION


def test_agent_tenant_isolation(isolated_client):
    base = "/api/v1/business-admin/agents"
    admin1 = login_headers(
        isolated_client, "admin1@example.com"
    )
    admin2 = login_headers(
        isolated_client, "admin2@example.com"
    )
    response = isolated_client.get(
        base,
        headers=admin1
    )
    assert response.status_code == 200
    assert [
        item["id"] for item in response.json()
    ] == [4]
    response = isolated_client.patch(
        base + "/5/status",
        json={"is_active": False},
        headers=admin1
    )
    assert response.status_code == 404
    response = isolated_client.get(
        base,
        headers=admin2
    )
    assert response.status_code == 200
    assert response.json()[0]["id"] == 5
    assert response.json()[0]["is_active"] is True
