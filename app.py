from flask import Flask, jsonify, request
from models import db, Order
import logging
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///orders.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)
logging.basicConfig(level=logging.INFO)

@app.before_request
def log_request():
    logging.info(f"{request.method} {request.path} - {request.remote_addr}")
def success_response(data, code=200):
    return jsonify({"status": "success", "data": data}), code

def error_response(message, code=400):
    return jsonify({"status": "error", "message": message}), code
API_KEY = "secret123"

@app.before_request
def check_api_key():
    if request.method in ["POST", "PUT", "DELETE"]:
        key = request.headers.get("X-API-KEY")
        if key != API_KEY:
            return error_response("Unauthorized", 401)

# DB
with app.app_context():
    db.create_all()
    if not Order.query.first():
        demo_orders = [
            Order(item="Laptop", quantity=2),
            Order(item="Phone", quantity=5),
            Order(item="Tablet", quantity=1)
        ]
        db.session.add_all(demo_orders)
        db.session.commit()


@app.route("/orders", methods=["GET"])
def get_orders():
    try:
        limit = int(request.args.get("limit", 10))
        offset = int(request.args.get("offset", 0))
    except ValueError:
        return error_response("Limit and offset must be integers", 400)

    item_filter = request.args.get("item", type=str)
    sort_field = request.args.get("sort", default="id", type=str)
    sort_order = request.args.get("order", default="asc", type=str)

    query = Order.query

    if item_filter:
        query = query.filter(Order.item.ilike(f"%{item_filter}%"))

    # Choose sort column
    if sort_field == "quantity":
        sort_column = Order.quantity
    else:
        sort_column = Order.id

    # Apply sort order
    if sort_order == "desc":
        query = query.order_by(sort_column.desc())
    else:
        query = query.order_by(sort_column.asc())

    # Apply pagination
    orders = query.offset(offset).limit(limit).all()

    data = [{"id": o.id, "item": o.item, "quantity": o.quantity} for o in orders]
    return success_response(data)

@app.route("/orders/<int:order_id>", methods=["GET"])
def get_order(order_id):
    order = Order.query.get(order_id)
    if order:
        return success_response({"id": order.id, "item": order.item, "quantity": order.quantity})
    return error_response("Order not found", 404)

@app.route("/orders", methods=["POST"])
def add_order():
    data = request.json
    if not data or "item" not in data or "quantity" not in data:
        return error_response("Missing 'item' or 'quantity' field", 400)

    if not isinstance(data["quantity"], int):
        return error_response("Quantity must be an integer", 400)

    new_order = Order(item=data["item"], quantity=data["quantity"])
    db.session.add(new_order)
    db.session.commit()
    return success_response({"id": new_order.id, "item": new_order.item, "quantity": new_order.quantity}, 201)

@app.route("/orders/<int:order_id>", methods=["PUT"])
def update_order(order_id):
    order = Order.query.get(order_id)
    if not order:
        return error_response("Order not found", 404)

    data = request.json
    if not data:
        return error_response("No update data provided", 400)

    if "item" in data:
        order.item = data["item"]
    if "quantity" in data:
        if not isinstance(data["quantity"], int):
            return error_response("Quantity must be an integer", 400)
        order.quantity = data["quantity"]

    db.session.commit()
    return success_response({"id": order.id, "item": order.item, "quantity": order.quantity})
@app.route("/orders/<int:order_id>", methods=["DELETE"])
def delete_order(order_id):
    order = Order.query.get(order_id)
    if not order:
        return error_response("Order not found", 404)

    db.session.delete(order)
    db.session.commit()
    return success_response({"message": f"Order {order_id} deleted"})

@app.route("/health", methods=["GET"])
def health_check():
    return success_response({"service": "orders-api", "status": "running"})
if __name__ == "__main__":
    app.run(debug=True)
