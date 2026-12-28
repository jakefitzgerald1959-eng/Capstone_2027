from flask import Blueprint, g, jsonify, request
from capstone_app.auth.decorators import jwt_required
from capstone_app.extensions import db
from capstone_app.models import Order, User

orders_bp = Blueprint("orders", __name__, url_prefix="/orders")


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


def _is_admin() -> bool:
    actor = db.session.get(User, g.user_id)
    return bool(actor and actor.role == "admin")


def _get_order_or_error(order_id: int):
    order = db.session.get(Order, order_id)
    if order is None:
        return None, (jsonify({"error": "not_found", "message": "Order not found."}), 404)
    if order.user_id != g.user_id and not _is_admin():
        return None, (jsonify({"error": "forbidden", "message": "Access denied."}), 403)
    return order, None


@orders_bp.get("")
@jwt_required
def list_orders():
    if _is_admin():
        rows = Order.query.order_by(Order.id.desc()).all()
    else:
        rows = Order.query.filter_by(user_id=g.user_id).order_by(Order.id.desc()).all()
    return jsonify([_serialize_order(r) for r in rows]), 200


@orders_bp.post("")
@jwt_required
def create_order():
    data = request.get_json(silent=True) or {}
    event_title = str(data.get("event_title", "")).strip()
    item_type = str(data.get("item_type", "")).strip()
    try:
        quantity = int(data.get("quantity", 0))
    except (TypeError, ValueError):
        quantity = 0

    if not event_title or not item_type or quantity < 1:
        return jsonify({"error": "validation_error", "message": "event_title, item_type, and positive quantity are required."}), 400

    order = Order(
        user_id=g.user_id,
        event_title=event_title,
        item_type=item_type,
        quantity=quantity,
        status="pending",
    )
    db.session.add(order)
    db.session.commit()
    return jsonify(_serialize_order(order)), 201


@orders_bp.get("/<int:order_id>")
@jwt_required
def get_order(order_id: int):
    order, error = _get_order_or_error(order_id)
    if error is not None:
        return error
    return jsonify(_serialize_order(order)), 200


@orders_bp.patch("/<int:order_id>")
@jwt_required
def update_order(order_id: int):
    order, error = _get_order_or_error(order_id)
    if error is not None:
        return error

    data = request.get_json(silent=True) or {}
    if "status" in data and data["status"] is not None:
        order.status = str(data["status"]).strip()
    if "quantity" in data and data["quantity"] is not None:
        try:
            qty = int(data["quantity"])
        except (TypeError, ValueError):
            return jsonify({"error": "validation_error", "message": "quantity must be an integer."}), 400
        if qty < 1:
            return jsonify({"error": "validation_error", "message": "quantity must be at least 1."}), 400
        order.quantity = qty

    db.session.commit()
    return jsonify(_serialize_order(order)), 200


@orders_bp.delete("/<int:order_id>")
@jwt_required
def delete_order(order_id: int):
    order, error = _get_order_or_error(order_id)
    if error is not None:
        return error

    db.session.delete(order)
    db.session.commit()
    return jsonify({"deleted": True, "id": order_id}), 200
