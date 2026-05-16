from src.auth.security import create_access_token, create_refresh_token


def test_login_success(client, admin_user):
    response = client.post(
        "/auth/login",
        data={"username": admin_user.emp_name, "password": "Password1!"},
    )
    assert response.status_code == 200
    payload = response.json()
    assert "access_token" in payload
    assert "refresh_token" in payload
    assert payload["type"] == "bearer"


def test_access_token_allows_me(client, admin_user):
    token = create_access_token({"sub": admin_user.emp_name})
    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["emp_name"] == admin_user.emp_name


def test_refresh_token_rejected_for_me(client, admin_user):
    token = create_refresh_token({"sub": admin_user.emp_name})
    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 401
