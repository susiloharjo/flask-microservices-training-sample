import redis
import json
import psycopg2
from flask import Flask, jsonify

app = Flask(__name__)

DB_CONFIG = {
    "host": "localhost",
    "port": 5442,
    "database": "microservices_db",
    "user": "user",
    "password": "password"
}

@app.route('/orders/<int:user_id>', methods=['GET'])
def get_user_orders(user_id):
    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()
    cur.execute("SELECT order_id, product, amount, status FROM orders_saga WHERE user_id_int = %s", (user_id,))
    # Note: adding user_id_int to Sample 3's table for easy lookup in this demo
    rows = cur.fetchall()
    orders = [{"id": r[0], "product": r[1], "amount": r[2], "status": r[3]} for r in rows]
    cur.close()
    conn.close()
    return jsonify(orders)

def init_db():
    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()
    cur.execute("ALTER TABLE orders_saga ADD COLUMN IF NOT EXISTS user_id_int INT DEFAULT 10")
    conn.commit()
    cur.close()
    conn.close()

if __name__ == "__main__":
    init_db()
    print("[Order Service 3] Running on port 5002...")
    app.run(port=5002)
