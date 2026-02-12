import psycopg2
import redis
import json
import time

DB_CONFIG = {
    "host": "localhost",
    "port": 5442,
    "database": "microservices_db",
    "user": "user",
    "password": "password"
}

r = redis.Redis(host='localhost', port=6379, decode_responses=True)

def start_relay():
    print("[Relay] Polling 'outbox' table for new events...")
    
    while True:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()
        
        # Ambil event yang belum diproses
        cur.execute("SELECT id, event_type, payload FROM outbox WHERE processed = FALSE FOR UPDATE SKIP LOCKED")
        events = cur.fetchall()
        
        for event in events:
            event_id, event_type, payload = event
            
            try:
                # Kirim ke Redis
                message = {
                    "event": event_type,
                    "data": payload
                }
                r.publish("reliable_events", json.dumps(message))
                
                # Tandai sudah diproses
                cur.execute("UPDATE outbox SET processed = TRUE WHERE id = %s", (event_id,))
                conn.commit()
                print(f"[Relay] Event {event_id} ({event_type}) published to Redis and marked processed.")
                
            except Exception as e:
                conn.rollback()
                print(f"[Relay] Failed to publish event {event_id}: {e}")
        
        cur.close()
        conn.close()
        time.sleep(2) # Polling tiap 2 detik

if __name__ == "__main__":
    start_relay()
