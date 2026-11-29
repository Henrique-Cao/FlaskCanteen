from datetime import datetime

from flask import Blueprint, redirect, render_template, request, url_for
from sqlalchemy import or_
from app.models import MenuItem, Order, OrderItem
from app.services.order_service import build_order_item_details
order_confirmation_bp = Blueprint("order_confirmation", __name__)


@order_confirmation_bp.app_template_filter("timeago")
def timeago(value):
    """Format a datetime as a human-readable relative time."""
    if not isinstance(value, datetime):
        return ""

    now = datetime.now(value.tzinfo) if value.tzinfo else datetime.now()
    seconds = max(0, int((now - value).total_seconds()))
    if seconds < 60:
        return "just now"
    if seconds < 3600:
        amount, unit = seconds // 60, "minute"
    elif seconds < 86400:
        amount, unit = seconds // 3600, "hour"
    elif seconds < 604800:
        amount, unit = seconds // 86400, "day"
    elif seconds < 2592000:
        amount, unit = seconds // 604800, "week"
    elif seconds < 31536000:
        amount, unit = seconds // 2592000, "month"
    else:
        amount, unit = seconds // 31536000, "year"

    return f"{amount} {unit}{'' if amount == 1 else 's'} ago"
 



@order_confirmation_bp.route("/track")
def track():
    print("track route is being used")
    raw_q = request.args.get("order_number", "").strip()
    clean_q = raw_q.lstrip("#")  # Handles both "#ORD-0450" and "ORD-0450"
    
    if not clean_q:
        return redirect(url_for("main.index"))  # Adjust to your home blueprint endpoint

    # Match exact order number (case-insensitive) OR phone number (newest order first)
    print(f"Searching for order with query: {clean_q}")

    normalized_q = clean_q.lstrip("#").strip()
    if normalized_q.isdigit():
        normalized_q = f"ORD-{normalized_q.zfill(4)}"

    order = (
        Order.query.filter(Order.order_number.ilike(normalized_q)).first()
        if normalized_q
        else None
    )
    print(f"Found order: {order}")
    if order:
        
        return redirect(
            url_for("order_confirmation.index", order_number=order.order_number)
        )

    total_amount = 0
    # Reuses your existing confirmation template's empty/not-found state
    return render_template(
        "order_confirmation/order_confirmation.html",
        order=None,
        order_items=[],
        order_number=raw_q,
        items_with_details=[],
        total_amount = total_amount
    )


@order_confirmation_bp.route("/<order_number>")
def index(order_number):
    print("index route is being used")
    clean_number = order_number.strip().lstrip("#")

    order = Order.query.filter(Order.order_number.ilike(clean_number)).first()
    order_items = []
    items_with_details = []
    total_amount = 0
    now = datetime.now(order.created_at.tzinfo) if order and order.created_at.tzinfo else datetime.now()
    if order:
        # Single JOIN query instead of querying MenuItem inside a loop
        results = (
            OrderItem.query.join(MenuItem, OrderItem.menu_item_id == MenuItem.id)
            .add_entity(MenuItem)
            .filter(OrderItem.order_id == order.id)
            .all()
        )

        for order_item, menu_item in results:
            order_items.append(order_item)
            items_with_details.append(build_order_item_details(order_item, menu_item))

    total_amount = sum(item["total_price"] for item in items_with_details)
    elapsed_time_mins = (now - order.created_at).total_seconds() / 60 if order else None
    return render_template(
        "order_confirmation/order_confirmation.html",
        order=order,
        order_items=order_items,
        order_number=order.order_number if order else clean_number,
        items_with_details=items_with_details,
        total_amount=total_amount,
        elapsed_time_mins=elapsed_time_mins
    )

@order_confirmation_bp.route("/<int:order_id>/status", methods=["GET"])
def order_status_partial(order_id):
    order = Order.query.get_or_404(order_id)
    order_status = order.status
    if order_status == Order.STATUS_PENDING:
        order.status = 'preparing'
    return render_template("partials/_order_status_card.html", order=order, order_status=order_status)




 