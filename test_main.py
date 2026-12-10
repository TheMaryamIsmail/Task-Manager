import pytest
from fastapi.testclient import TestClient
from main import app, reset_db

client = TestClient(app)


@pytest.fixture(autouse=True)
def clear_state_before_each_test():
    reset_db()


def test_frontend_dashboard_renders():
    client.post("/tasks", json={"title": "Verify Jinja2 UI", "priority": "high"})
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "TaskFlow CI/CD Studio" in response.text
    assert "Verify Jinja2 UI" in response.text


def test_local_media_assets_served():
    assets = [
        "/media/hero-banner.svg",
        "/media/icon-check.svg",
        "/media/icon-pending.svg",
        "/media/icon-trash.svg",
        "/media/icon-pipeline.svg",
        "/media/empty-tasks.svg",
    ]
    for asset_url in assets:
        res = client.get(asset_url)
        assert res.status_code == 200
        assert "image/svg+xml" in res.headers["content-type"]


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy", "service": "taskflow-ci-cd"}


def test_create_task_success():
    response = client.post("/tasks", json={"title": "Deploy CI/CD Pipeline", "priority": "high"})
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["title"] == "Deploy CI/CD Pipeline"
    assert data["priority"] == "high"
    assert data["completed"] is False


def test_create_task_validation_error():
    response = client.post("/tasks", json={"title": "Hi", "priority": "urgent"})
    assert response.status_code == 422


def test_list_and_toggle_tasks():
    client.post("/tasks", json={"title": "Write unit tests", "priority": "high"})
    client.post("/tasks", json={"title": "Update README", "priority": "low"})
    client.patch("/tasks/1/complete")

    all_tasks = client.get("/tasks").json()
    assert len(all_tasks) == 2

    completed_tasks = client.get("/tasks?completed=true").json()
    assert len(completed_tasks) == 1
    assert completed_tasks[0]["title"] == "Write unit tests"


def test_complete_nonexistent_task():
    response = client.patch("/tasks/999/complete")
    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"


def test_delete_task():
    client.post("/tasks", json={"title": "Temporary task"})
    delete_res = client.delete("/tasks/1")
    assert delete_res.status_code == 204

    get_res = client.get("/tasks")
    assert get_res.json() == []
