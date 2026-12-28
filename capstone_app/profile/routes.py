from flask import Blueprint, g, jsonify, request
from sqlalchemy.exc import IntegrityError

from capstone_app.auth.decorators import jwt_required
from capstone_app.extensions import db
from capstone_app.models import User

profile_bp = Blueprint("profile", __name__, url_prefix="/profile")

FORBIDDEN_FIELDS = {"id", "role", "password", "password_hash", "created_at"}
ALLOWED_FIELDS = {"email"}


def _serialize_user(user: User) -> dict:
    return {
        "id": user.id,
        "email": user.email,
        "created_at": user.created_at.isoformat() if user.created_at else None,
    }


def _current_user():
    try:
        uid = int(g.user_id)
    except (TypeError, ValueError):
        return None, (jsonify({"error": "missing or invalid token"}), 401)
    user = db.session.get(User, uid)
    if user is None:
        return None, (jsonify({"error": "user not found"}), 404)
    return user, None


@profile_bp.get("")
@jwt_required
def get_profile():
    user, err = _current_user()
    if err:
        return err
    return jsonify(_serialize_user(user)), 200


@profile_bp.patch("")
@jwt_required
def update_profile():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"error": "Invalid JSON body."}), 400

    forbidden_sent = sorted(FORBIDDEN_FIELDS.intersection(payload.keys()))
    if forbidden_sent:
        return jsonify({"error": f"cannot update fields: {', '.join(forbidden_sent)}"}), 400

    unknown_sent = sorted(set(payload.keys()) - ALLOWED_FIELDS)
    if unknown_sent:
        return jsonify({"error": f"unsupported fields: {', '.join(unknown_sent)}"}), 400

    user, err = _current_user()
    if err:
        return err

    if "email" in payload:
        email = str(payload["email"]).strip().lower()
        if not email or "@" not in email:
            return jsonify({"error": "invalid email"}), 400
        existing = User.query.filter(User.email == email, User.id != user.id).first()
        if existing is not None:
            return jsonify({"error": "email already in use"}), 409
        user.email = email
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            return jsonify({"error": "email already in use"}), 409

    return jsonify(_serialize_user(user)), 200
