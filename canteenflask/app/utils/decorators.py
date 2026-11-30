# app/utils/decorators.py
from functools import wraps
from flask import abort, redirect, url_for, request, jsonify
from flask_login import current_user

# def admin_required(f):
#     @wraps(f)
#     def decorated_function(*args, **kwargs):
#         # Check 1: Is someone logged in?
#         if not current_user.is_authenticated:
#             if request.is_json:
#                 return jsonify({"success": False, "message": "Authentication required."}), 401
#             # Must return here so unauthenticated requests never fall through
#             return redirect(url_for("main.index"))

#         # Check 2: Are they an admin?
#         # Safe check in case role attribute is missing
#         if getattr(current_user, "role", None) != "admin" and not getattr(current_user, "is_admin", False):
#             if request.is_json:
#                 return jsonify({"success": False, "message": "Admin privileges required."}), 403
#             abort(403)

#         return f(*args, **kwargs)
#     return decorated_function

def _is_api_request() -> bool:
    """Detects JSON API or XHR requests that expect JSON status codes instead of HTML redirects."""
    return (
        request.path.startswith("/api/")
        or request.is_json
        or "application/json" in request.headers.get("Accept", "")
    )


def admin_required(f):
    """Enforces authentication (401) and admin role (403) at the endpoint boundary."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # 1. Authentication check
        if not current_user.is_authenticated:
            if request.headers.get("HX-Request") == "true":
                return "", 401, {"HX-Redirect": url_for("auth.login")}
            if _is_api_request():
                return jsonify({"error": "Authentication required"}), 401
            return redirect(url_for("auth.login", next=request.url))

        # 2. Role authorization check (supports either `role == 'admin'` or boolean `is_admin`)
        is_admin = (
            getattr(current_user, "role", None) == "admin"
            or getattr(current_user, "is_admin", False)
        )
        if not is_admin:
            if _is_api_request():
                return jsonify({"error": "Admin privileges required"}), 403
            return "Forbidden: Admin privileges required", 403

        return f(*args, **kwargs)

    return decorated_function