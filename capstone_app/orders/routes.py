from flask import Blueprint, abort, g, jsonify, request
from sqlalchemy import func, select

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
    try:
        page = int(request.args.get("page", 1))
        per_page = int(request.args.get("per_page", 20))
    except ValueError:
        abort(400, description="page and per_page must be integers.")

    if page < 1:
        abort(400, description="page must be greater than or equal to 1.")

    if per_page < 1 or per_page > 50:
        abort(400, description="per_page must be between 1 and 50.")

    is_admin = _is_admin()
    count_stmt = select(func.count()).select_from(Order)
    query_stmt = select(Order)

    if not is_admin:
        count_stmt = count_stmt.where(Order.user_id == g.user_id)
        query_stmt = query_stmt.where(Order.user_id == g.user_id)

    total = db.session.scalar(count_stmt) or 0
    pages = (total + per_page - 1) // per_page if total else 0

    orders = db.session.scalars(
        query_stmt.order_by(Order.id.asc())
        .limit(per_page)
        .offset((page - 1) * per_page)
    ).all()

    return (
        jsonify(
            {
                "data": {
                    "items": [_serialize_order(o) for o in orders],
                    "page": page,
                    "per_page": per_page,
                    "total": total,
                    "pages": pages,
                }
            }
        ),
        200,
    )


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