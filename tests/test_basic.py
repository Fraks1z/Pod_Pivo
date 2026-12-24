def test_register_and_duplicate(client, user_data):
    r = client.post("/register", data=user_data, follow_redirects=False)
    assert r.status_code in (302, 303, 200)
    r2 = client.post("/register", data=user_data, follow_redirects=False)
    assert r2.status_code in (400, 200)


def test_login_wrong_password(client, user_data):
    client.post("/register", data=user_data, follow_redirects=False)
    r = client.post("/login", data={"username": user_data["username"], "password": "wrong"},
                    follow_redirects=False)
    assert r.status_code == 401 or r.status_code == 200


def test_entries_requires_auth(client):
    r = client.get("/entries", follow_redirects=False)
    assert r.status_code in (302, 303, 401)


def test_login_success_and_create_entry(client, user_data):
    client.post("/register", data=user_data, follow_redirects=False)
    r = client.post("/login", data={"username": user_data["username"], "password": user_data["password"]},
                    follow_redirects=False)
    assert r.status_code in (302, 303)
    assert "session_id" in client.cookies

    r = client.get("/entries")
    assert r.status_code == 200


def test_api_status_change(client, user_data):
    client.post("/register", data=user_data, follow_redirects=False)
    client.post("/login", data={"username": user_data["username"], "password": user_data["password"]},
                follow_redirects=False)
    r = client.post("/api/entries/999/status", json={"status": "watching"})
    assert r.status_code in (200, 401, 403, 404)
    data = r.json()
    assert data.get("ok") is False


def test_validation_invalid_rating(client, user_data):
    client.post("/register", data=user_data, follow_redirects=False)
    client.post("/login", data={"username": user_data["username"], "password": user_data["password"]},
                follow_redirects=False)
    r = client.post("/entries/new", data={
        "title_id": "1", "status": "watching", "rating": "99", "review": ""
    }, follow_redirects=False)
    assert r.status_code in (422, 400, 200)