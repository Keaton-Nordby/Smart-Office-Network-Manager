from __future__ import annotations

from functools import wraps
from typing import Callable, Any

from . import db


def get_user_by_username(username: str) -> dict[str, Any] | None:
    rows = db.db.query("SELECT * FROM users WHERE username=?", (username,))
    if not rows:
        return None
    row = rows[0]
    return {k: row[k] for k in row.keys()}


def require_admin(func: Callable[..., Any]) -> Callable[..., Any]:
    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        acting_user = kwargs.get("acting_user")
        if not acting_user:
            raise PermissionError("acting_user is required for admin operations")
        user = get_user_by_username(acting_user)
        if not user:
            raise PermissionError("User not found")
        if user["role"] != "admin":
            raise PermissionError("Admin role required")
        return func(*args, **kwargs)

    return wrapper


