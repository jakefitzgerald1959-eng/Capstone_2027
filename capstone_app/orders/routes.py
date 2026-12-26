from flask import Blueprint, g, jsonify, request

from capstone_app.auth.decorators import jwt_required
from capstone_app.extensions import db
from capstone_app.models import Order, User

orders_bp = Blueprint("orders", __name__, url_prefix="/orders")

ALLOWED_STATUSES = {"pending", "in_progress", "completed", "cancelled"}


def _current_user():
    try:
        uid = int(g.user_id)
    except (TypeError, ValueError):
        return None
    return db.session.get(User, uid)


def _serialize_order(order: Order) -> dict:
    return {
        "id": order.id,
        "user_id": order.user_id,
        "event_title": order.event_title,
        "item_type": order.item_type,
        "quantity": order.quantity,
        "status": order.status,
        "created_at": order.created_at.isoformat() if order.created_at else None,
    }


@orders_bp.get("")
@jwt_required
def list_orders():
    user = _current_user()
    if user is None:
        return jsonify({"error": "missing or invalid token"}), 401

    if (user.role or "").strip().lower() == "admin":
        orders = Order.query.order_by(Order.id.desc()).all()
    else:
        orders = Order.query.filter_by(user_id=user.id).order_by(Order.id.desc()).all()

    return jsonify({"orders": [_serialize_order(o) for o in orders]}), 200


@orders_bp.post("")
@jwt_required
def create_order():
    user = _current_user()
    if user is None:
        return jsonify({"error": "missing or invalid token"}), 401

    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"error": "invalid json payload"}), 400

    event_title = str(payload.get("event_title", "")).strip()
    item_type = str(payload.get("item_type", "")).strip()
    quantity = payload.get("quantity", 1)

    if not event_title or not item_type:
        return jsonify({"error": "event_title and item_type are required"}), 400
    if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity < 1:
        return jsonify({"error": "quantity must be a positive integer"}), 400

    order = Order(
        user_id=user.id,
        event_title=event_title,
        item_type=item_type,
        quantity=quantity,
    )
    db.session.add(order)
    db.session.commit()
    return jsonify(_serialize_order(order)), 201


@orders_bp.get("/<int:order_id>")
@jwt_required
def get_order(order_id: int):
    user = _current_user()
    if user is None:
        return jsonify({"error": "missing or invalid token"}), 401

    order = db.session.get(Order, order_id)
    if order is None:
        return jsonify({"error": "order not found"}), 404

    is_admin = (user.role or "").strip().lower() == "admin"
    if order.user_id != user.id and not is_admin:
        return jsonify({"error": "forbidden"}), 403

    return jsonify(_serialize_order(order)), 200


@orders_bp.patch("/<int:order_id>")
@jwt_required
def update_order_status(order_id: int):
    user = _current_user()
    if user is None:
        return jsonify({"error": "missing or invalid token"}), 401

    order = db.session.get(Order, order_id)
    if order is None:
        return jsonify({"error": "order not found"}), 404

    is_admin = (user.role or "").strip().lower() == "admin"
    if order.user_id != user.id and not is_admin:
        return jsonify({"error": "forbidden"}), 403

    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"error": "invalid json payload"}), 400

    status = str(payload.get("status", "")).strip().lower()
    if status not in ALLOWED_STATUSES:
        return jsonify({"error": "invalid status"}), 400

    order.status = status
    db.session.commit()
    return jsonify(_serialize_order(order)), 200
