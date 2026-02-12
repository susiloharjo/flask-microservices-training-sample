import requests
from flask import Flask, jsonify

app = Flask(__name__)

USER_SERVICE_URL = "http://localhost:5001/user"
ORDER_SERVICE_URL = "http://localhost:5002/orders"

@app.route('/dashboard/<int:user_id>', methods=['GET'])
def get_user_dashboard(user_id):
    print(f"[Gateway] Aggregating data for user {user_id}...")
    
    # 1. Get User Info
    try:
        user_res = requests.get(f"{USER_SERVICE_URL}/{user_id}")
        user_data = user_res.json() if user_res.status_code == 200 else {"error": "User service down"}
    except:
        user_data = {"error": "User service unreachable"}

    # 2. Get Order History
    try:
        order_res = requests.get(f"{ORDER_SERVICE_URL}/{user_id}")
        order_data = order_res.json() if order_res.status_code == 200 else []
    except:
        order_data = {"error": "Order service unreachable"}

    # 3. Stitch Data
    combined = {
        "user_profile": user_data,
        "recent_orders": order_data,
        "summary": {
            "total_orders": len(order_data) if isinstance(order_data, list) else 0,
            "source": "API Gateway Aggregator"
        }
    }
    
    return jsonify(combined)

if __name__ == "__main__":
    print("[Gateway Service] Running on port 5000...")
    print("Test URL: http://localhost:5000/dashboard/10")
    app.run(port=5000)
