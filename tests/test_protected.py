def test_get_profile_authenticated(client, auth_tokens):
    response = client.get(
        "/users/me",
        headers={"Authorization": f"Bearer {auth_tokens['access_token']}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "test@example.com"

def test_get_profile_no_token(client):
    response = client.get("/users/me")
    assert response.status_code == 401 # Missing Bearer token

def test_get_profile_invalid_token(client):
    response = client.get(
        "/users/me",
        headers={"Authorization": "Bearer totally.invalid.token"}
    )
    assert response.status_code == 401

def test_dashboard_authenticated(client, auth_tokens):
    response = client.get(
        "/users/dashboard",
        headers={"Authorization": f"Bearer {auth_tokens['access_token']}"}
    )
    assert response.status_code == 200
    assert "Welcome" in response.json()["message"]
