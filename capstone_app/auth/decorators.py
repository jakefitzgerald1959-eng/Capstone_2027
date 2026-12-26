from functools import wraps

import jwt
from flask import current_app, g, jsonify, request
from jwt import InvalidTokenError


def jwt_required(fn):
    """Verify Bearer JWT against JWT_SECRET/JWT_ALGORITHM and attach claims to flask.g."""

    @wraps(fn)
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        parts = auth_header.split()
        if len(parts) != 2 or parts[0].lower() != "bearer":
            return jsonify({"error": "missing or invalid token"}), 401

        token = parts[1]
        secret = current_app.config.get("JWT_SECRET")
        algorithm = current_app.config.get("JWT_ALGORITHM", "HS256")
        if not secret:
            return jsonify({"error": "missing or invalid token"}), 401

        try:
            payload = jwt.decode(token, secret, algorithms=[algorithm])
        except InvalidTokenError:
            return jsonify({"error": "missing or invalid token"}), 401

        if not isinstance(payload, dict):
            return jsonify({"error": "missing or invalid token"}), 401

        raw_sub = payload.get("sub")
        try:
            user_id = int(raw_sub)
        except (TypeError, ValueError):
            return jsonify({"error": "missing or invalid token"}), 401

        g.user_id = user_id
        g.jwt_claims = payload
        return fn(*args, **kwargs)

    return wrapper
