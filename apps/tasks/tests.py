import pytest
from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APIClient

from .models import Task


@pytest.mark.django_db
class TestTaskCRUD:
    def setup_method(self):
        self.client = APIClient()
        self.user1 = User.objects.create_user(
            username="user1",
            email="user1@example.com",
            password="pass123",
        )
        self.user2 = User.objects.create_user(
            username="user2",
            email="user2@example.com",
            password="pass123",
        )
        self.login_user1()

    def login_user1(self):
        response = self.client.post(
            "/api/auth/login/",
            {
                "username": "user1",
                "password": "pass123",
            },
        )
        token = response.data["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    def login_user2(self):
        response = self.client.post(
            "/api/auth/login/",
            {
                "username": "user2",
                "password": "pass123",
            },
        )
        token = response.data["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    def test_create_task(self):
        """Test creating a task."""
        response = self.client.post(
            "/api/tasks/",
            {
                "title": "Test Task",
                "description": "This is a test task",
                "status": "TODO",
                "priority": "HIGH",
                "due_date": "2025-12-31",
            },
        )
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data["title"] == "Test Task"
        assert response.data["owner_username"] == "user1"
        assert Task.objects.count() == 1

    def test_list_own_tasks(self):
        """Test listing only own tasks."""
        Task.objects.create(
            owner=self.user1,
            title="User1 Task",
            status="TODO",
        )
        Task.objects.create(
            owner=self.user2,
            title="User2 Task",
            status="TODO",
        )
        response = self.client.get("/api/tasks/")
        assert response.status_code == status.HTTP_200_OK
        assert response.data["count"] == 1
        assert response.data["results"][0]["title"] == "User1 Task"

    def test_retrieve_task(self):
        """Test retrieving a specific task."""
        task = Task.objects.create(
            owner=self.user1,
            title="Retrievable Task",
            status="IN_PROGRESS",
        )
        response = self.client.get(f"/api/tasks/{task.id}/")
        assert response.status_code == status.HTTP_200_OK
        assert response.data["title"] == "Retrievable Task"

    def test_cannot_retrieve_other_users_task(self):
        """Test that users cannot retrieve other users' tasks."""
        task = Task.objects.create(
            owner=self.user2,
            title="Other User Task",
            status="TODO",
        )
        response = self.client.get(f"/api/tasks/{task.id}/")
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_update_task(self):
        """Test updating a task."""
        task = Task.objects.create(
            owner=self.user1,
            title="Original Title",
            status="TODO",
        )
        response = self.client.put(
            f"/api/tasks/{task.id}/",
            {
                "title": "Updated Title",
                "status": "IN_PROGRESS",
                "priority": "MEDIUM",
            },
        )
        assert response.status_code == status.HTTP_200_OK
        assert response.data["title"] == "Updated Title"
        assert response.data["status"] == "IN_PROGRESS"

    def test_partial_update_task(self):
        """Test partial update of a task."""
        task = Task.objects.create(
            owner=self.user1,
            title="Original Title",
            status="TODO",
            priority="LOW",
        )
        response = self.client.patch(
            f"/api/tasks/{task.id}/",
            {
                "status": "DONE",
            },
        )
        assert response.status_code == status.HTTP_200_OK
        assert response.data["title"] == "Original Title"
        assert response.data["status"] == "DONE"
        assert response.data["priority"] == "LOW"

    def test_delete_task(self):
        """Test deleting a task."""
        task = Task.objects.create(
            owner=self.user1,
            title="Deletable Task",
            status="TODO",
        )
        response = self.client.delete(f"/api/tasks/{task.id}/")
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert Task.objects.filter(id=task.id).count() == 0

    def test_cannot_delete_other_users_task(self):
        """Test that users cannot delete other users' tasks."""
        task = Task.objects.create(
            owner=self.user2,
            title="Other User Task",
            status="TODO",
        )
        response = self.client.delete(f"/api/tasks/{task.id}/")
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert Task.objects.filter(id=task.id).count() == 1

    def test_filter_tasks_by_status(self):
        """Test filtering tasks by status."""
        Task.objects.create(owner=self.user1, title="Todo Task", status="TODO")
        Task.objects.create(owner=self.user1, title="Done Task", status="DONE")

        response = self.client.get("/api/tasks/?status=TODO")
        assert response.status_code == status.HTTP_200_OK
        assert response.data["count"] == 1
        assert response.data["results"][0]["status"] == "TODO"

    def test_search_tasks_by_title(self):
        """Test searching tasks by title."""
        Task.objects.create(
            owner=self.user1,
            title="Python Assignment",
            status="TODO",
        )
        Task.objects.create(
            owner=self.user1,
            title="Django Project",
            status="TODO",
        )

        response = self.client.get("/api/tasks/?search=Python")
        assert response.status_code == status.HTTP_200_OK
        assert response.data["count"] == 1
        assert "Python" in response.data["results"][0]["title"]

    def test_order_tasks(self):
        """Test ordering tasks."""
        task1 = Task.objects.create(owner=self.user1, title="First", status="TODO")
        task2 = Task.objects.create(owner=self.user1, title="Second", status="TODO")

        response = self.client.get("/api/tasks/?ordering=created_at")
        assert response.status_code == status.HTTP_200_OK
        assert response.data["results"][0]["id"] == task1.id
        assert response.data["results"][1]["id"] == task2.id

    def test_task_summary(self):
        """Test task summary endpoint."""
        Task.objects.create(owner=self.user1, title="Task1", status="TODO")
        Task.objects.create(owner=self.user1, title="Task2", status="IN_PROGRESS")
        Task.objects.create(owner=self.user1, title="Task3", status="DONE")

        response = self.client.get("/api/tasks/summary/")
        assert response.status_code == status.HTTP_200_OK
        assert response.data["total_tasks"] == 3
        assert response.data["by_status"]["todo"] == 1
        assert response.data["by_status"]["in_progress"] == 1
        assert response.data["by_status"]["done"] == 1

    def test_unauthenticated_cannot_create_task(self):
        """Test that unauthenticated users cannot create tasks."""
        self.client.credentials()
        response = self.client.post(
            "/api/tasks/",
            {
                "title": "Test Task",
            },
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

