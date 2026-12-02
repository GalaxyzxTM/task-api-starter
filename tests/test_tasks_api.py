"""API behaviour tests, one requirement of docs/API_SPEC.md each.

Covers the four required kinds: success, bad input, status change, error case.
Every test gets a fresh in-memory database through the `client` fixture (conftest.py).
"""


def create_task(client, title="Write CI"):
    """Create a task through the API and return its JSON body (fails the test if not 201)."""
    response = client.post("/tasks", json={"title": title})
    assert response.status_code == 201
    return response.json()


# --- Success -------------------------------------------------------------------------------------

def test_create_task_starts_as_todo(client):
    # Spec: POST /tasks -> 201 with the task; new tasks start with status "todo".
    response = client.post("/tasks", json={"title": "Write CI"})
    assert response.status_code == 201
    body = response.json()
    assert isinstance(body["id"], int)
    assert body["title"] == "Write CI"
    assert body["status"] == "todo"


def test_list_tasks_returns_created_tasks_ordered_by_id(client):
    # Spec: GET /tasks -> 200, array ordered by id.
    first = create_task(client, "First")
    second = create_task(client, "Second")
    response = client.get("/tasks")
    assert response.status_code == 200
    assert [task["id"] for task in response.json()] == [first["id"], second["id"]]


def test_create_task_accepts_title_of_exactly_120_chars(client):
    # Boundary of the 1-120 rule: 120 is still valid.
    response = client.post("/tasks", json={"title": "x" * 120})
    assert response.status_code == 201


# --- Bad input -----------------------------------------------------------------------------------

def test_create_task_rejects_empty_title(client):
    # Spec: title must be 1-120 characters -> empty title is 422 and nothing is stored.
    response = client.post("/tasks", json={"title": ""})
    assert response.status_code == 422
    assert client.get("/tasks").json() == []


def test_create_task_rejects_title_over_120_chars(client):
    # One character past the limit -> 422.
    response = client.post("/tasks", json={"title": "x" * 121})
    assert response.status_code == 422


# --- Status change -------------------------------------------------------------------------------

def test_update_status_to_done_is_saved(client):
    # Spec: PATCH /tasks/{id} with a valid status -> 200 and the change is stored.
    task = create_task(client)
    response = client.patch(f"/tasks/{task['id']}", json={"status": "done"})
    assert response.status_code == 200
    assert response.json()["status"] == "done"
    assert client.get("/tasks").json()[0]["status"] == "done"


def test_update_status_to_in_progress_is_saved(client):
    # Spec: in_progress is the third valid status -> 200 and the change is stored.
    task = create_task(client)
    response = client.patch(f"/tasks/{task['id']}", json={"status": "in_progress"})
    assert response.status_code == 200
    assert response.json()["status"] == "in_progress"
    assert client.get("/tasks").json()[0]["status"] == "in_progress"


def test_update_rejects_invalid_status(client):
    # Spec: valid statuses are todo, in_progress, done -> anything else is 422, task unchanged.
    task = create_task(client)
    response = client.patch(f"/tasks/{task['id']}", json={"status": "finished"})
    assert response.status_code == 422
    assert client.get("/tasks").json()[0]["status"] == "todo"


# --- Error case ----------------------------------------------------------------------------------

def test_update_unknown_task_returns_404(client):
    # Spec: PATCH on an id that does not exist -> 404.
    response = client.patch("/tasks/999", json={"status": "done"})
    assert response.status_code == 404


def test_delete_task_returns_204_and_removes_it(client):
    # Spec: DELETE /tasks/{id} -> 204 with an empty body; the task is gone from the list.
    task = create_task(client)
    response = client.delete(f"/tasks/{task['id']}")
    assert response.status_code == 204
    assert response.content == b""
    assert client.get("/tasks").json() == []


def test_delete_unknown_task_returns_404(client):
    # Spec: DELETE on an id that does not exist -> 404.
    response = client.delete("/tasks/999")
    assert response.status_code == 404
