from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .filters import TaskFilter
from .models import Task
from .permissions import IsOwner
from .serializers import TaskSerializer


class TaskViewSet(viewsets.ModelViewSet):
    """
    ViewSet for CRUD operations on Task objects.
    - Users can only see and manage their own tasks.
    - Supports filtering, searching, and ordering.
    """
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated, IsOwner]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = TaskFilter
    search_fields = ["title", "description"]
    ordering_fields = ["created_at", "due_date", "priority"]
    ordering = ["-created_at"]

    def get_queryset(self):
        """Return only tasks belonging to the authenticated user."""
        return Task.objects.filter(owner=self.request.user)

    def perform_create(self, serializer):
        """Assign the current user as the task owner."""
        serializer.save(owner=self.request.user)

    @action(detail=False, methods=["get"], url_path="summary")
    def summary(self, request):
        """
        Get a summary of tasks for the authenticated user.
        """
        tasks = Task.objects.filter(owner=request.user)
        summary = {
            "total_tasks": tasks.count(),
            "by_status": {
                "todo": tasks.filter(status="TODO").count(),
                "in_progress": tasks.filter(status="IN_PROGRESS").count(),
                "done": tasks.filter(status="DONE").count(),
            },
            "by_priority": {
                "low": tasks.filter(priority="LOW").count(),
                "medium": tasks.filter(priority="MEDIUM").count(),
                "high": tasks.filter(priority="HIGH").count(),
            },
        }
        return Response(summary, status=status.HTTP_200_OK)

