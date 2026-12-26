from functools import wraps
import jwt
from flask import current_app, g, jsonify, request


def jwt_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        parts = auth_header.split()
        if len(parts) != 2 or parts[0].lower() != "bearer":
            return jsonify({"error": "missing or invalid token"}), 401

        token = parts[1]
        try:
            claims = jwt.decode(
                token,
                current_app.config["JWT_SECRET"],
                algorithms=[current_app.config["JWT_ALGORITHM"]],
            )
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "token has expired"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "missing or invalid token"}), 401

        g.jwt_claims = claims
        g.user_id = claims.get("sub")
        return fn(*args, **kwargs)

    return wrapper
