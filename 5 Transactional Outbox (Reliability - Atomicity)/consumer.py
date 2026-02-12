import redis
import json

r = redis.Redis(host='localhost', port=6379, decode_responses=True)

def start_consumer():
    sub = r.pubsub()
    sub.subscribe("reliable_events")
    print("[Consumer] Listening for reliable events from Outbox Relay...")
    
    for message in sub.listen():
        if message['type'] == 'message':
            data = json.loads(message['data'])
            print(f"--- Event Received via Relay ---")
            print(f"Event: {data['event']}")
            print(f"Data: {data['data']}")
            print(f"-------------------------------")

if __name__ == "__main__":
    start_consumer()
