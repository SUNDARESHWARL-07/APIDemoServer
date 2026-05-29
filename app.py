from flask import Flask, jsonify, request

app = Flask(__name__)

# Sample data
sales_orders = [
    {"id": 1, "item": "Laptop", "quantity": 2},
    {"id": 2, "item": "Phone", "quantity": 5}
]

@app.route("/orders", methods=["GET"])
def get_orders():
    return jsonify(sales_orders)

@app.route("/orders/<int:order_id>", methods=["GET"])
def get_order(order_id):
    order = next((o for o in sales_orders if o["id"] == order_id), None)
    return jsonify(order) if order else (jsonify({"error": "Not found"}), 404)

@app.route("/orders", methods=["POST"])
def add_order():
    new_order = request.json
    sales_orders.append(new_order)
    return jsonify(new_order), 201

if __name__ == "__main__":
    app.run(debug=True)
