import redis
import json
import psycopg2
import random

DB_CONFIG = {
    "host": "localhost",
    "port": 5442,
    "database": "microservices_db",
    "user": "user",
    "password": "password"
}

r = redis.Redis(host='localhost', port=6379, decode_responses=True)

def init_db():
    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS user_payments (
            user_id TEXT PRIMARY KEY,
            balance INT
        )
    """)
    cur.execute("INSERT INTO user_payments (user_id, balance) VALUES (%s, %s) ON CONFLICT DO NOTHING", ("user_1", 30000000))
    conn.commit()
    cur.close()
    conn.close()

def listen_events():
    sub = r.pubsub()
    sub.subscribe("saga_events")
    print("[Payment Service] Listening for saga events...")

    for message in sub.listen():
        if message['type'] == 'message':
            data = json.loads(message['data'])
            
            if data['event'] == "STOCK_RESERVED":
                print(f"\n[Payment Service] Received EVENT: STOCK_RESERVED (Order: {data['order_id']})")
                process_payment(data)

def process_payment(data):
    order_id = data['order_id']
    amount = data['amount']
    
    print(f"[Payment Service] Processing payment for Order {order_id} (Amount: {amount})...")
    
    if random.random() < 0.3:
        print(f"[Payment Service] !!! PAYMENT FAILED for Order {order_id} !!!")
        print(f"[Payment Service] Triggering COMPENSATION: Sending COMPENSATE_STOCK for {data['product']}.")
        
        # Trigger Compensation to Warehouse
        r.publish("saga_events", json.dumps({
            "event": "COMPENSATE_STOCK",
            "product": data['product']
        }))
        
        # Trigger Fail to Order Service
        r.publish("saga_events", json.dumps({
            "event": "ORDER_FAILED",
            "order_id": order_id,
            "reason": "PAYMENT_FAILED"
        }))
    else:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()
        cur.execute("UPDATE user_payments SET balance = balance - %s WHERE user_id = %s", (amount, "user_1"))
        conn.commit()
        cur.close()
        conn.close()
        
        print(f"[Payment Service] Payment SUCCESS for Order {order_id}.")
        r.publish("saga_events", json.dumps({
            "event": "PAYMENT_CONFIRMED",
            "order_id": order_id
        }))

if __name__ == "__main__":
    init_db()
    listen_events()
