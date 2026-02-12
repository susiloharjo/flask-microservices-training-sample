import redis
import json
import time

r = redis.Redis(host='localhost', port=6379, decode_responses=True)

MAX_RETRIES = 3

def process_task(task_data):
    # Simulasi logika processing
    payload = task_data.get("payload", {})
    
    if payload.get("force_fail"):
        print(f"   [!] Processing task {task_data['task_id']} FAILED (Simulated Error)")
        raise Exception("Database Connection Timeout")
    
    print(f"   [OK] Task {task_data['task_id']} processed successfully.")

def start_consumer():
    print("[Consumer] Waiting for tasks in 'task_queue'...")
    
    while True:
        # Blokir nunggu pesan dari queue (RPOP)
        result = r.brpop("task_queue", timeout=5)
        
        if result:
            _, message = result
            task_data = json.loads(message)
            task_id = task_data['task_id']
            
            try:
                print(f"[Consumer] Picked up task {task_id}")
                process_task(task_data)
            except Exception as e:
                task_data["retry_count"] += 1
                
                if task_data["retry_count"] <= MAX_RETRIES:
                    print(f"   [Retry] Task {task_id} failed. Retrying ({task_data['retry_count']}/{MAX_RETRIES})...")
                    time.sleep(1) # Gap sebentar sebelum retry
                    r.lpush("task_queue", json.dumps(task_data)) # Masukkan lagi ke antrian
                else:
                    print(f"   [CRITICAL] Task {task_id} failed after {MAX_RETRIES} retries. Moving to DLQ.")
                    r.lpush("dead_letter_queue", json.dumps(task_data))

if __name__ == "__main__":
    start_consumer()
