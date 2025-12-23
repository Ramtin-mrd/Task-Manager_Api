from rest_framework.permissions import BasePermission


class IsOwner(BasePermission):
    """
    Custom permission to ensure users can only access their own tasks.
    """

    def has_object_permission(self, request, view, obj):
        return obj.owner == request.user
