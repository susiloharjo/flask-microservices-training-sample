import psycopg2
import json
import uuid

DB_CONFIG = {
    "host": "localhost",
    "port": 5442,
    "database": "microservices_db",
    "user": "user",
    "password": "password"
}

def init_db():
    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()
    # Tabel Bisnis Utama
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users_v2 (
            user_id SERIAL PRIMARY KEY,
            username TEXT,
            points INT
        )
    """)
    # Tabel Outbox (Satu DB dengan Bisnis)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS outbox (
            id UUID PRIMARY KEY,
            aggregate_type TEXT,
            aggregate_id TEXT,
            event_type TEXT,
            payload JSONB,
            processed BOOLEAN DEFAULT FALSE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    cur.close()
    conn.close()

def update_user_points(username, points):
    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()
    
    try:
        # MULAI TRANSAKSI
        # Psycopg2 mulai transaksi otomatis saat cursor dibuat/execute pertama
        
        # 1. Update Tabel Bisnis
        cur.execute("INSERT INTO users_v2 (username, points) VALUES (%s, %s) RETURNING user_id", (username, points))
        user_id = cur.fetchone()[0]
        
        # 2. Simpan Event ke Outbox (ATOMIK dalam transaksi yang sama)
        event_id = str(uuid.uuid4())
        payload = {"user_id": user_id, "username": username, "added_points": points}
        
        cur.execute("""
            INSERT INTO outbox (id, aggregate_type, aggregate_id, event_type, payload)
            VALUES (%s, %s, %s, %s, %s)
        """, (event_id, "USER", str(user_id), "POINTS_ADDED", json.dumps(payload)))
        
        # COMMIT SEMUANYA
        conn.commit()
        print(f"[Service] DB Updated & Event stored in Outbox table (Atomic). User: {username}")
        
    except Exception as e:
        conn.rollback()
        print(f"[Service] Transaction FAILED. Rollback performed. Error: {e}")
    finally:
        cur.close()
        conn.close()

if __name__ == "__main__":
    init_db()
    
    import sys
    name = sys.argv[1] if len(sys.argv) > 1 else "Andi"
    update_user_points(name, 100)
