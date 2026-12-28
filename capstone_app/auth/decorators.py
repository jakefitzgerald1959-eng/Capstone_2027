from functools import wraps
import jwt
from flask import current_app, g, jsonify, request


def jwt_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        parts = auth_header.split()
        if len(parts) != 2 or parts[0].lower() != "bearer":
            return jsonify({"error": "unauthorized", "message": "Missing or invalid token."}), 401

        token = parts[1]
        try:
            claims = jwt.decode(
                token,
                current_app.config["JWT_SECRET"],
                algorithms=[current_app.config["JWT_ALGORITHM"]],
            )
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "unauthorized", "message": "Token has expired."}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "unauthorized", "message": "Missing or invalid token."}), 401

        g.jwt_claims = claims
        sub = claims.get("sub")
        try:
            g.user_id = int(sub) if sub is not None else None
        except (TypeError, ValueError):
            g.user_id = sub
        return fn(*args, **kwargs)

    return wrapper


def roles_required(*allowed_roles):
    allowed = {r.strip().lower() for r in allowed_roles}

    def decorator(fn):
        @wraps(fn)
        @jwt_required
        def wrapper(*args, **kwargs):
            claims = getattr(g, "jwt_claims", {}) or {}
            role = str(claims.get("role", "")).strip().lower()
            if role not in allowed:
                return jsonify({"error": "forbidden", "message": "You do not have access to this resource."}), 403
            return fn(*args, **kwargs)

        return wrapper

    return decorator
