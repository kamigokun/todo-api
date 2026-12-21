def test_register_success(client):
    """Test that a new user can register successfully"""
    response = client.post("/register", json={
        "name": "John Doe",
        "email": "john@example.com",
        "password": "password123"
    })
    assert response.status_code == 200
    assert "token" in response.json()


def test_register_duplicate_email(client):
    """Test that registering with same email fails"""
    # Register first time
    client.post("/register", json={
        "name": "John Doe",
        "email": "john@example.com",
        "password": "password123"
    })

    # Try registering again with same email
    response = client.post("/register", json={
        "name": "Jane Doe",
        "email": "john@example.com",
        "password": "password456"
    })
    assert response.status_code == 400
    assert "Email already registered" in response.json()["detail"]


def test_login_success(client):
    """Test that a registered user can login"""
    # Register first
    client.post("/register", json={
        "name": "John Doe",
        "email": "john@example.com",
        "password": "password123"
    })

    # Then login
    response = client.post("/login", json={
        "email": "john@example.com",
        "password": "password123"
    })
    assert response.status_code == 200
    assert "token" in response.json()


def test_login_wrong_password(client):
    """Test that wrong password returns 401"""
    client.post("/register", json={
        "name": "John Doe",
        "email": "john@example.com",
        "password": "password123"
    })

    response = client.post("/login", json={
        "email": "john@example.com",
        "password": "wrongpassword"
    })
    assert response.status_code == 401


def test_login_nonexistent_email(client):
    """Test that login with fake email returns 401"""
    response = client.post("/login", json={
        "email": "nobody@example.com",
        "password": "password123"
    })
    assert response.status_code == 401