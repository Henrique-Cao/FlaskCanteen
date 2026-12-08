from flask import Blueprint, render_template,redirect, url_for, request, flash
from app.services.order_service import build_order_item_details, get_session_order_ids
from app.models import Category, MenuItem, Order, OrderItem
from flask_login import current_user
main_bp = Blueprint("main", __name__)
 
 
@main_bp.route("/")
def index():
    categories = Category.query.all()
    menu_items = MenuItem.query.all()
    order_ids = get_session_order_ids()
    recent_orders = Order.query.filter(Order.id.in_(order_ids)).all() if order_ids else []
    orders_by_id = {order.id: order for order in recent_orders}
    recent_orders = [orders_by_id[order_id] for order_id in reversed(order_ids) if order_id in orders_by_id]

    # Logout any existing user when visiting the index page
    if current_user.is_authenticated:
        from flask_login import logout_user
        logout_user()
    
    return render_template("main/index.html", categories=categories, menu_items=menu_items, recent_orders=recent_orders)

@main_bp.route("/menu")
def menu():
    categories = Category.query.all()
    menu_items = MenuItem.query.all()
    return render_template("menu/menu.html", categories=categories, menu_items=menu_items)

@main_bp.route("/confirmation/<order_number>")
def confirmation(order_number):
    # get the order details from the database using the order_number
    order = Order.query.filter(
        Order.order_number == order_number,
        Order.id.in_(get_session_order_ids())
    ).first()
    if order is None:
        return "Order not found or unavailable.", 404
    order_items = OrderItem.query.filter_by(order_id=order.id).all() if order else []
    items_with_details = []
    for item in order_items:
        menu_item = MenuItem.query.get(item.menu_item_id)
        if menu_item:
            items_with_details.append(build_order_item_details(item, menu_item))
        
    return render_template("order_confirmation/order_confirmation.html", order=order, order_items=order_items, order_number=order_number, items_with_details=items_with_details )


@main_bp.route("/track_order", methods=["GET", "POST"])
def track_order():
    return redirect(url_for("main.index", _anchor="track"))