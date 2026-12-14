"""Role-based access control (RBAC) decorators."""

from __future__ import annotations

from collections.abc import Callable
from functools import wraps
from typing import Any

from flask import abort
from flask_login import current_user

from app.extensions import login_manager


def role_required(*role_codes: str) -> Callable[..., Any]:
    """Restrict route access to authenticated, active users matching one of role_codes."""

    def decorator(view_func: Callable[..., Any]) -> Callable[..., Any]:
        @wraps(view_func)
        def wrapped_view(*args: Any, **kwargs: Any) -> Any:
            if not current_user.is_authenticated:
                return login_manager.unauthorized()
            if not getattr(current_user, "is_active", False):
                abort(403)
            if role_codes and not current_user.has_any_role(*role_codes):
                abort(403)
            return view_func(*args, **kwargs)

        return wrapped_view

    return decorator
