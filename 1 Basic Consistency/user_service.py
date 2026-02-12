import redis
import json

# Hubungkan ke Redis (sebagai Message Broker)
r = redis.Redis(host='localhost', port=6379, decode_responses=True)

def update_user_profile(user_id, new_name):
    # 1. Simpan ke Database Lokal User Service (Simulasi)
    print(f"[User Service] Update DB Lokal: User {user_id} -> {new_name}")
    
    # 2. Buat Pesan Event
    event_data = {
        "event": "USER_RENAMED",
        "data": {
            "id": user_id,
            "name": new_name
        }
    }
    
    # 3. Teriak ke semua orang lewat channel 'user_updates'
    r.publish('user_updates', json.dumps(event_data))
    print(f"[User Service] Event disebarkan: USER_RENAMED")

if __name__ == "__main__":
    update_user_profile(10, "Eko Susilo Harjo")