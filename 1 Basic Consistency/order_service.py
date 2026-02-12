import redis
import json
import psycopg2

# Konfigurasi Database
DB_CONFIG = {
    "host": "localhost",
    "database": "microservices_db",
    "user": "user",
    "password": "password",
    "port": 5442
}

def init_db():
    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()
    # Buat tabel jika belum ada
    cur.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id SERIAL PRIMARY KEY,
            user_id INT,
            user_name TEXT,
            product TEXT
        )
    """)
    # Masukkan data awal jika kosong (untuk demo)
    cur.execute("SELECT COUNT(*) FROM orders")
    if cur.fetchone()[0] == 0:
        cur.execute("INSERT INTO orders (user_id, user_name, product) VALUES (10, 'Budi Lama', 'Laptop Gaming')")
    conn.commit()
    cur.close()
    conn.close()

init_db()

r = redis.Redis(host='localhost', port=6379, decode_responses=True)
mobile_sub = r.pubsub()
mobile_sub.subscribe('user_updates')

print("[Order Service] Sedang menunggu kabar perubahan user...")

for message in mobile_sub.listen():
    if message['type'] == 'message':
        event = json.loads(message['data'])
        
        if event['event'] == "USER_RENAMED":
            user_id = event['data']['id']
            new_name = event['data']['name']
            
            # Update Database PostgreSQL Order Service
            conn = psycopg2.connect(**DB_CONFIG)
            cur = conn.cursor()
            cur.execute("UPDATE orders SET user_name = %s WHERE user_id = %s", (new_name, user_id))
            conn.commit()
            cur.close()
            conn.close()
            
            print(f"---")
            print(f"[Order Service] Notifikasi diterima!")
            print(f"[Order Service] Sync PostgreSQL: User {user_id} sekarang namanya {new_name}")
            print(f"[Order Service] Data di tabel 'orders' telah diperbarui.")