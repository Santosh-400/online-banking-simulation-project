# app/roles.py
from functools import wraps
from flask import abort
from flask_jwt_extended import get_jwt, jwt_required

def require_roles(*allowed_roles):
    """
    Decorator for API endpoints. Example:
      @bp.get("/admin/stats")
      @jwt_required()
      @require_roles("admin")
      def stats(): ...
    """
    def decorator(fn):
      @wraps(fn)
      def wrapper(*args, **kwargs):
          claims = get_jwt()
          role = claims.get("role", "user")
          if role not in allowed_roles:
              abort(403, description="Forbidden: requires role " + " or ".join(allowed_roles))
          return fn(*args, **kwargs)
      return wrapper
    return decorator
