def test_create_todo_success(client, registered_user):
    """Test creating a todo when authenticated"""
    response = client.post(
        "/todos",
        json={"title": "Buy groceries", "description": "Buy milk"},
        headers={"Authorization": f"Bearer {registered_user}"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Buy groceries"
    assert data["status"] == "pending"


def test_create_todo_unauthorized(client):
    """Test that creating todo without token fails"""
    response = client.post(
        "/todos",
        json={"title": "Buy groceries"}
    )
    assert response.status_code == 401


def test_get_todos(client, registered_user):
    """Test getting paginated todos"""
    # Create 2 todos first
    client.post(
        "/todos",
        json={"title": "Todo 1"},
        headers={"Authorization": f"Bearer {registered_user}"}
    )
    client.post(
        "/todos",
        json={"title": "Todo 2"},
        headers={"Authorization": f"Bearer {registered_user}"}
    )

    # Get todos
    response = client.get(
        "/todos?page=1&limit=10",
        headers={"Authorization": f"Bearer {registered_user}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 2
    assert len(data["data"]) == 2
    assert data["page"] == 1


def test_update_todo_success(client, registered_user):
    """Test updating your own todo"""
    # Create a todo
    create = client.post(
        "/todos",
        json={"title": "Original title"},
        headers={"Authorization": f"Bearer {registered_user}"}
    )
    todo_id = create.json()["id"]

    # Update it
    response = client.put(
        f"/todos/{todo_id}",
        json={"title": "Updated title", "status": "done"},
        headers={"Authorization": f"Bearer {registered_user}"}
    )
    assert response.status_code == 200
    assert response.json()["title"] == "Updated title"
    assert response.json()["status"] == "done"


def test_update_todo_wrong_owner(client, registered_user):
    """Test that you can't update someone else's todo"""
    # Create todo with user 1
    create = client.post(
        "/todos",
        json={"title": "User 1 todo"},
        headers={"Authorization": f"Bearer {registered_user}"}
    )
    todo_id = create.json()["id"]

    # Register user 2
    user2 = client.post("/register", json={
        "name": "User 2",
        "email": "user2@example.com",
        "password": "password123"
    }).json()["token"]

    # Try to update user 1's todo with user 2's token
    response = client.put(
        f"/todos/{todo_id}",
        json={"title": "Hacked!"},
        headers={"Authorization": f"Bearer {user2}"}
    )
    assert response.status_code == 403


def test_delete_todo_success(client, registered_user):
    """Test deleting your own todo, and that it is really gone."""
    create = client.post(
        "/todos",
        json={"title": "To be deleted"},
        headers={"Authorization": f"Bearer {registered_user}"}
    )
    todo_id = create.json()["id"]

    response = client.delete(
        f"/todos/{todo_id}",
        headers={"Authorization": f"Bearer {registered_user}"}
    )
    assert response.status_code == 204

    # A 204 alone doesn't prove anything was deleted.
    # Fetch the list again and confirm the todo is gone.
    remaining = client.get(
        "/todos",
        headers={"Authorization": f"Bearer {registered_user}"}
    )
    assert remaining.json()["total"] == 0


def test_delete_todo_wrong_owner(client, registered_user):
    """Test that you can't delete someone else's todo"""
    create = client.post(
        "/todos",
        json={"title": "User 1 todo"},
        headers={"Authorization": f"Bearer {registered_user}"}
    )
    todo_id = create.json()["id"]

    user2 = client.post("/register", json={
        "name": "User 2",
        "email": "user2@example.com",
        "password": "password123"
    }).json()["token"]

    response = client.delete(
        f"/todos/{todo_id}",
        headers={"Authorization": f"Bearer {user2}"}
    )
    assert response.status_code == 403


def test_todos_isolation(client, registered_user):
    """Test that users only see their own todos"""
    # Create todo with user 1
    client.post(
        "/todos",
        json={"title": "User 1 todo"},
        headers={"Authorization": f"Bearer {registered_user}"}
    )

    # Register user 2 and create their todo
    user2 = client.post("/register", json={
        "name": "User 2",
        "email": "user2@example.com",
        "password": "password123"
    }).json()["token"]

    client.post(
        "/todos",
        json={"title": "User 2 todo"},
        headers={"Authorization": f"Bearer {user2}"}
    )

    # User 1 should only see their own todo
    response = client.get(
        "/todos",
        headers={"Authorization": f"Bearer {registered_user}"}
    )
    assert response.json()["total"] == 1
    assert response.json()["data"][0]["title"] == "User 1 todo"