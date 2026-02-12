import redis
import json
import psycopg2
import uuid
import time

# DB Config (Localhost as requested)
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
        CREATE TABLE IF NOT EXISTS orders_saga (
            order_id TEXT PRIMARY KEY,
            product TEXT,
            amount INT,
            status TEXT
        )
    """)
    conn.commit()
    cur.close()
    conn.close()

def create_order(product, amount):
    order_id = str(uuid.uuid4())[:8]
    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()
    cur.execute("INSERT INTO orders_saga (order_id, product, amount, status) VALUES (%s, %s, %s, %s)", 
                (order_id, product, amount, "PENDING"))
    conn.commit()
    cur.close()
    conn.close()

    event = {
        "event": "ORDER_CREATED",
        "order_id": order_id,
        "product": product,
        "amount": amount
    }
    r.publish("saga_events", json.dumps(event))
    print(f"[Order Service] Order {order_id} created. Status: PENDING. Event Published.")

def listen_events():
    sub = r.pubsub()
    sub.subscribe("saga_events")
    print("[Order Service] Listening for saga events...")

    for message in sub.listen():
        if message['type'] == 'message':
            data = json.loads(message['data'])
            
            if data['event'] == "PAYMENT_CONFIRMED":
                update_order_status(data['order_id'], "SUCCESS")
                print(f"[Order Service] Order {data['order_id']} SUCCESS! Payment confirmed.")

            elif data['event'] == "ORDER_FAILED":
                update_order_status(data['order_id'], "FAILED")
                print(f"[Order Service] Order {data['order_id']} FAILED. Reason: {data.get('reason')}")

def update_order_status(order_id, status):
    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()
    cur.execute("UPDATE orders_saga SET status = %s WHERE order_id = %s", (status, order_id))
    conn.commit()
    cur.close()
    conn.close()

if __name__ == "__main__":
    init_db()
    
    # Simple CLI to trigger order
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "create":
        create_order("MacBook M3", 25000000)
    else:
        listen_events()
