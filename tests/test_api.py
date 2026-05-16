from src.auth.security import create_access_token


def _auth_headers(username: str) -> dict[str, str]:
    token = create_access_token({"sub": username})
    return {"Authorization": f"Bearer {token}"}


def test_create_device(client, admin_user):
    response = client.post(
        "/device/add_device/",
        json={
            "dev_name": "Laptop",
            "dev_type": "IT",
            "dev_serial_number": "SN-123",
        },
        headers=_auth_headers(admin_user.emp_name),
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["dev_name"] == "Laptop"
    assert payload["dev_serial_number"] == "SN-123"


def test_create_employee(client, admin_user):
    response = client.post(
        "/employee/create_emp/",
        json={
            "emp_name": "john",
            "emp_first_name": "John",
            "emp_last_name": "Doe",
            "is_admin": False,
            "emp_email": "john@example.com",
            "emp_phone_number": "123456789",
            "emp_password": "Password1!",
        },
        headers=_auth_headers(admin_user.emp_name),
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["emp_name"] == "john"
    assert payload["emp_email"] == "john@example.com"
