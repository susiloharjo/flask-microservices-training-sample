import redis
import json
from flask import Flask, jsonify

app = Flask(__name__)

# Mock DB
user_db = {
    10: {"id": 10, "name": "Eko Susilo Harjo", "status": "Active", "email": "eko@example.com"}
}

r = redis.Redis(host='localhost', port=6379, decode_responses=True)

@app.route('/user/<int:user_id>', methods=['GET'])
def get_user(user_id):
    user = user_db.get(user_id)
    if user:
        return jsonify(user)
    return jsonify({"error": "User not found"}), 404

def update_user_profile(user_id, new_name):
    if user_id in user_db:
        user_db[user_id]["name"] = new_name
    
    event_data = {
        "event": "USER_RENAMED",
        "data": {"id": user_id, "name": new_name}
    }
    r.publish('user_updates', json.dumps(event_data))
    print(f"[User Service 3] Profile Updated and Event Published")

if __name__ == "__main__":
    print("[User Service 3] Running on port 5001...")
    app.run(port=5001)
