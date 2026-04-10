"""
API integration tests.
Uses an in-memory SQLite DB spun up fresh for every test — no state leaks between tests.
"""

import pytest
from app import create_app, db as _db


# ── Fixtures ──────────────────────────────────────────────────────────────────

@pytest.fixture(scope="function")
def app():
    app = create_app()
    app.config.update({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "JWT_SECRET_KEY": "test-secret",
    })
    with app.app_context():
        _db.create_all()
        yield app
        _db.session.remove()
        _db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def auth_headers(client):
    """Register a user and return JWT auth headers."""
    client.post("/api/auth/register", json={
        "username": "testuser",
        "email": "test@example.com",
        "password": "securepass123",
    })
    res = client.post("/api/auth/login", json={
        "email": "test@example.com",
        "password": "securepass123",
    })
    token = res.get_json()["token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def two_players(client, auth_headers):
    """Create two players and return their IDs."""
    r1 = client.post("/api/players/", json={"name": "Alice", "email": "alice@test.com"}, headers=auth_headers)
    r2 = client.post("/api/players/", json={"name": "Bob",   "email": "bob@test.com"},   headers=auth_headers)
    return r1.get_json()["id"], r2.get_json()["id"]


# ── Auth ──────────────────────────────────────────────────────────────────────

class TestAuth:
    def test_register_success(self, client):
        res = client.post("/api/auth/register", json={
            "username": "sahil", "email": "sahil@test.com", "password": "password123"
        })
        assert res.status_code == 201
        assert "token" in res.get_json()

    def test_register_duplicate_email(self, client):
        payload = {"username": "u1", "email": "x@test.com", "password": "password123"}
        client.post("/api/auth/register", json=payload)
        payload["username"] = "u2"
        res = client.post("/api/auth/register", json=payload)
        assert res.status_code == 409

    def test_register_short_password(self, client):
        res = client.post("/api/auth/register", json={
            "username": "u1", "email": "x@test.com", "password": "short"
        })
        assert res.status_code == 400

    def test_login_success(self, client):
        client.post("/api/auth/register", json={
            "username": "u1", "email": "u@test.com", "password": "password123"
        })
        res = client.post("/api/auth/login", json={
            "email": "u@test.com", "password": "password123"
        })
        assert res.status_code == 200
        assert "token" in res.get_json()

    def test_login_wrong_password(self, client):
        client.post("/api/auth/register", json={
            "username": "u1", "email": "u@test.com", "password": "password123"
        })
        res = client.post("/api/auth/login", json={
            "email": "u@test.com", "password": "wrongpassword"
        })
        assert res.status_code == 401

    def test_protected_route_without_token(self, client):
        res = client.get("/api/players/")
        assert res.status_code == 401


# ── Players ───────────────────────────────────────────────────────────────────

class TestPlayers:
    def test_create_player(self, client, auth_headers):
        res = client.post("/api/players/", json={
            "name": "Alice", "email": "alice@test.com"
        }, headers=auth_headers)
        assert res.status_code == 201
        assert res.get_json()["name"] == "Alice"

    def test_create_player_duplicate_email(self, client, auth_headers):
        client.post("/api/players/", json={"name": "Alice", "email": "alice@test.com"}, headers=auth_headers)
        res = client.post("/api/players/", json={"name": "Alice2", "email": "alice@test.com"}, headers=auth_headers)
        assert res.status_code == 409

    def test_list_players(self, client, auth_headers, two_players):
        res = client.get("/api/players/", headers=auth_headers)
        assert res.status_code == 200
        assert len(res.get_json()) == 2

    def test_get_nonexistent_player(self, client, auth_headers):
        res = client.get("/api/players/999", headers=auth_headers)
        assert res.status_code == 404

    def test_player_stats_no_matches(self, client, auth_headers, two_players):
        p1_id, _ = two_players
        res = client.get(f"/api/players/{p1_id}/stats", headers=auth_headers)
        data = res.get_json()
        assert data["total_matches"] == 0
        assert data["win_rate"] == 0.0

    def test_player_stats_after_match(self, client, auth_headers, two_players):
        p1_id, p2_id = two_players
        client.post("/api/matches/", json={
            "player1_id": p1_id, "player2_id": p2_id, "score": "21-15,21-18"
        }, headers=auth_headers)
        res = client.get(f"/api/players/{p1_id}/stats", headers=auth_headers)
        data = res.get_json()
        assert data["wins"] == 1
        assert data["losses"] == 0
        assert data["win_rate"] == 100.0


# ── Matches ───────────────────────────────────────────────────────────────────

class TestMatches:
    def test_log_valid_match(self, client, auth_headers, two_players):
        p1_id, p2_id = two_players
        res = client.post("/api/matches/", json={
            "player1_id": p1_id, "player2_id": p2_id, "score": "21-15,21-18"
        }, headers=auth_headers)
        assert res.status_code == 201
        assert res.get_json()["winner_id"] == p1_id

    def test_log_match_invalid_score(self, client, auth_headers, two_players):
        p1_id, p2_id = two_players
        res = client.post("/api/matches/", json={
            "player1_id": p1_id, "player2_id": p2_id, "score": "21-20,21-18"
        }, headers=auth_headers)
        assert res.status_code == 422
        assert "Invalid score" in res.get_json()["error"]

    def test_log_match_same_player_raises(self, client, auth_headers, two_players):
        p1_id, _ = two_players
        res = client.post("/api/matches/", json={
            "player1_id": p1_id, "player2_id": p1_id, "score": "21-15,21-18"
        }, headers=auth_headers)
        assert res.status_code == 400

    def test_log_match_missing_player(self, client, auth_headers, two_players):
        p1_id, _ = two_players
        res = client.post("/api/matches/", json={
            "player1_id": p1_id, "player2_id": 999, "score": "21-15,21-18"
        }, headers=auth_headers)
        assert res.status_code == 404

    def test_list_matches(self, client, auth_headers, two_players):
        p1_id, p2_id = two_players
        client.post("/api/matches/", json={
            "player1_id": p1_id, "player2_id": p2_id, "score": "21-15,21-18"
        }, headers=auth_headers)
        res = client.get("/api/matches/", headers=auth_headers)
        assert res.status_code == 200
        assert len(res.get_json()) == 1