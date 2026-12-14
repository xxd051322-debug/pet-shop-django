from functools import wraps
from django.core.exceptions import PermissionDenied


def staff_required(view_func):
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.is_staff:
            raise PermissionDenied("Доступ запрещен")
        return view_func(request, *args, **kwargs)
    return _wrapped