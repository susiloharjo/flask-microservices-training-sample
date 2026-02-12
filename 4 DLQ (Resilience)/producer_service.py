import redis
import json
import uuid

r = redis.Redis(host='localhost', port=6379, decode_responses=True)

def send_task(task_name, payload):
    task_id = str(uuid.uuid4())[:8]
    event = {
        "task_id": task_id,
        "task_name": task_name,
        "payload": payload,
        "retry_count": 0
    }
    # Gunakan list Redis (LPUSH) sebagai queue (bukan Pub/Sub) 
    # supaya pesan awet sampai diambil consumer
    r.lpush("task_queue", json.dumps(event))
    print(f"[Producer] Task {task_id} sent to queue: {task_name}")

if __name__ == "__main__":
    # Kirim task normal
    send_task("EMAIL_NOTIFY", {"to": "user@example.com", "msg": "Hello!"})
    
    # Kirim task yang sengaja rusak buat ngetes DLQ
    send_task("PROCESS_IMAGE", {"file": "corrupt_image.jpg", "force_fail": True})
