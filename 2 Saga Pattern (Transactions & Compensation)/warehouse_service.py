import redis
import json
import psycopg2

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
        CREATE TABLE IF NOT EXISTS warehouse_stock (
            product TEXT PRIMARY KEY,
            stock INT
        )
    """)
    # Seed data: Reset to 100 for demo
    cur.execute("INSERT INTO warehouse_stock (product, stock) VALUES (%s, %s) ON CONFLICT (product) DO UPDATE SET stock = EXCLUDED.stock", ("MacBook M3", 100))
    conn.commit()
    cur.close()
    conn.close()

def listen_events():
    sub = r.pubsub()
    sub.subscribe("saga_events")
    print("[Warehouse Service] Listening for saga events...")

    for message in sub.listen():
        if message['type'] == 'message':
            data = json.loads(message['data'])
            
            if data['event'] == "ORDER_CREATED":
                print(f"\n[Warehouse Service] Received EVENT: ORDER_CREATED (Order: {data['order_id']})")
                process_order(data)
            
            elif data['event'] == "COMPENSATE_STOCK":
                print(f"\n[Warehouse Service] Received EVENT: COMPENSATE_STOCK for {data['product']}")
                release_stock(data['product'], 1)
                print(f"[Warehouse Service] Stock for {data['product']} RELEASED (Compensation Successful).")

def process_order(data):
    product = data['product']
    order_id = data['order_id']
    
    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()
    cur.execute("SELECT stock FROM warehouse_stock WHERE product = %s", (product,))
    stock = cur.fetchone()[0]
    print(f"[Warehouse Service] Checking stock for {product}... Current Stock: {stock}")
    
    if stock > 0:
        cur.execute("UPDATE warehouse_stock SET stock = stock - 1 WHERE product = %s", (product,))
        conn.commit()
        print(f"[Warehouse Service] Stock RESERVED for {product}. New Stock: {stock - 1}. Sending Event: STOCK_RESERVED.")
        
        event = {
            "event": "STOCK_RESERVED",
            "order_id": order_id,
            "product": product,
            "amount": data['amount']
        }
        r.publish("saga_events", json.dumps(event))
    else:
        print(f"[Warehouse Service] Stock INSUFFICIENT for {product}. Order {order_id}.")
        event = {
            "event": "ORDER_FAILED",
            "order_id": order_id,
            "reason": "STOCK_INSUFFICIENT"
        }
        r.publish("saga_events", json.dumps(event))
    
    cur.close()
    conn.close()

def release_stock(product, qty):
    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()
    cur.execute("UPDATE warehouse_stock SET stock = stock + %s WHERE product = %s", (qty, product))
    conn.commit()
    cur.close()
    conn.close()

if __name__ == "__main__":
    init_db()
    listen_events()
