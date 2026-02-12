import redis
import json

r = redis.Redis(host='localhost', port=6379, decode_responses=True)

def start_monitor():
    print("[DLQ Monitor] Watching 'dead_letter_queue' for failed messages...")
    
    while True:
        result = r.brpop("dead_letter_queue", timeout=5)
        
        if result:
            _, message = result
            task_data = json.loads(message)
            print("--- ALERT ---")
            print(f"FAILED TASK DETECTED!")
            print(f"ID: {task_data['task_id']}")
            print(f"Type: {task_data['task_name']}")
            print(f"Payload: {task_data['payload']}")
            print(f"Final Retry Count: {task_data['retry_count']}")
            print("Action Needed: Manual inspection required.")
            print("-------------")

if __name__ == "__main__":
    start_monitor()
