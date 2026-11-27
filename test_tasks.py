"""Task CRUD, validation, authorisation and isolation."""


def test_tasks_require_authentication(client):
    assert client.get("/tasks").status_code == 401
    assert client.post("/tasks", json={"title": "x"}).status_code == 401


def test_create_and_read_task(client, auth_headers):
    created = client.post(
        "/tasks",
        json={"title": "Write integration tests", "priority": "high"},
        headers=auth_headers,
    )
    assert created.status_code == 201
    task = created.json()
    assert task["title"] == "Write integration tests"
    assert task["status"] == "todo"
    assert task["completed"] is False

    fetched = client.get(f"/tasks/{task['id']}", headers=auth_headers)
    assert fetched.status_code == 200
    assert fetched.json()["id"] == task["id"]


def test_list_tasks_and_filter_by_status(client, auth_headers):
    for title, status in [("a", "todo"), ("b", "done"), ("c", "todo")]:
        client.post(
            "/tasks", json={"title": title, "status": status}, headers=auth_headers
        )

    assert len(client.get("/tasks", headers=auth_headers).json()) == 3
    todos = client.get("/tasks?status=todo", headers=auth_headers).json()
    assert len(todos) == 2
    assert {t["title"] for t in todos} == {"a", "c"}


def test_partial_update(client, auth_headers):
    task_id = client.post(
        "/tasks", json={"title": "draft"}, headers=auth_headers
    ).json()["id"]

    updated = client.patch(
        f"/tasks/{task_id}",
        json={"title": "final", "priority": "low"},
        headers=auth_headers,
    )
    assert updated.status_code == 200
    body = updated.json()
    assert body["title"] == "final"
    assert body["priority"] == "low"
    assert body["status"] == "todo"  # untouched fields survive


def test_completing_a_task_sets_status_done(client, auth_headers):
    task_id = client.post(
        "/tasks", json={"title": "ship it"}, headers=auth_headers
    ).json()["id"]
    body = client.patch(
        f"/tasks/{task_id}", json={"completed": True}, headers=auth_headers
    ).json()
    assert body["completed"] is True
    assert body["status"] == "done"


def test_delete_task(client, auth_headers):
    task_id = client.post(
        "/tasks", json={"title": "temp"}, headers=auth_headers
    ).json()["id"]
    assert client.delete(f"/tasks/{task_id}", headers=auth_headers).status_code == 204
    assert client.get(f"/tasks/{task_id}", headers=auth_headers).status_code == 404


def test_missing_task_returns_404(client, auth_headers):
    assert client.get("/tasks/99999", headers=auth_headers).status_code == 404


def test_invalid_status_is_rejected(client, auth_headers):
    response = client.post(
        "/tasks", json={"title": "x", "status": "not-real"}, headers=auth_headers
    )
    assert response.status_code == 422


def test_empty_title_is_rejected(client, auth_headers):
    response = client.post("/tasks", json={"title": ""}, headers=auth_headers)
    assert response.status_code == 422


def test_users_cannot_see_each_others_tasks(client, auth_headers):
    mine = client.post(
        "/tasks", json={"title": "private"}, headers=auth_headers
    ).json()["id"]

    client.post(
        "/auth/register",
        json={"username": "mallory", "email": "mallory@example.com", "password": "secret123"},
    )
    other = client.post(
        "/auth/token", data={"username": "mallory", "password": "secret123"}
    ).json()["access_token"]
    other_headers = {"Authorization": f"Bearer {other}"}

    assert client.get("/tasks", headers=other_headers).json() == []
    assert client.get(f"/tasks/{mine}", headers=other_headers).status_code == 404
