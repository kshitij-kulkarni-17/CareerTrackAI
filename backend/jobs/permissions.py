
from rest_framework.permissions import BasePermission


class IsOwner(BasePermission):

    message = (
        "You do not have permission "
        "to access this object."
    )

    def has_object_permission(
        self, request, view, obj
    ):

        return (
            request.user.is_authenticated
            and obj.user_id == request.user.pk
        )
