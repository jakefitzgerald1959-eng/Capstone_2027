from datetime import datetime, timedelta, timezone

import jwt
from flask import Blueprint, current_app, g, jsonify, request
from sqlalchemy.exc import IntegrityError
from werkzeug.security import check_password_hash, generate_password_hash

from capstone_app.auth.decorators import jwt_required
from capstone_app.extensions import db
from capstone_app.models import User

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.get("/ping")
@jwt_required
def ping():
    return jsonify({"status": "auth-ok", "user_id": g.user_id}), 200


@auth_bp.post("/register")
def register():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"error": "Invalid JSON body."}), 400

    raw_email = payload.get("email")
    password = payload.get("password")

    if not isinstance(raw_email, str) or not raw_email.strip():
        return jsonify({"error": "Email is required."}), 400

    email = raw_email.strip().lower()
    if len(email) > 255:
        return jsonify({"error": "Email must be 255 characters or fewer."}), 400

    if not isinstance(password, str) or not password:
        return jsonify({"error": "Password is required."}), 400

    if len(password) < 8:
        return jsonify({"error": "Password must be at least 8 characters."}), 400

    if User.query.filter_by(email=email).first() is not None:
        return jsonify({"error": "Email already registered."}), 409

    user = User(
        email=email,
        password_hash=generate_password_hash(password),
    )
    db.session.add(user)

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Email already registered."}), 409

    return (
        jsonify(
            {
                "id": user.id,
                "email": user.email,
                "created_at": user.created_at.isoformat() if user.created_at else None,
            }
        ),
        201,
    )


@auth_bp.post("/login")
def login():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"error": "Invalid JSON body."}), 400

    raw_email = payload.get("email")
    password = payload.get("password")

    if not isinstance(raw_email, str) or not raw_email.strip():
        return jsonify({"error": "Email is required."}), 400
    if not isinstance(password, str) or not password.strip():
        return jsonify({"error": "Password is required."}), 400

    email = raw_email.strip().lower()
    user = User.query.filter_by(email=email).first()

    if user is None or not check_password_hash(user.password_hash, password):
        return jsonify({"error": "Invalid credentials"}), 401

    secret = current_app.config["JWT_SECRET"]
    alg = current_app.config["JWT_ALGORITHM"]
    minutes = int(current_app.config["JWT_EXP_MINUTES"])

    exp = datetime.now(timezone.utc) + timedelta(minutes=minutes)
    claims = {
        "sub": str(user.id),
        "role": "user",
        "exp": exp,
    }
    token = jwt.encode(claims, secret, algorithm=alg)

    return jsonify({"access_token": token}), 200
