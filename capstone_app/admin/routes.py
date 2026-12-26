from flask import Blueprint, g, jsonify

from capstone_app.auth.decorators import jwt_required
from capstone_app.extensions import db
from capstone_app.models import User

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.get("/ping")
@jwt_required
def admin_ping():
    try:
        uid = int(g.user_id)
    except (TypeError, ValueError):
        return jsonify({"error": "missing or invalid token"}), 401

    user = db.session.get(User, uid)
    if user is None:
        return jsonify({"error": "user not found"}), 404

    if (user.role or "").strip().lower() != "admin":
        return jsonify({"error": "forbidden"}), 403

    return jsonify({"status": "admin-ok", "user_id": user.id, "role": user.role}), 200
