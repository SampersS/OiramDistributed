import pickle
import time
import numpy as np
import redis
from common import MASTER_IP, REDIS_PORT,Q_TABLE_SHAPE, Q_KEY, q_to_bytes, q_from_bytes

r = redis.Redis(host=MASTER_IP, port=REDIS_PORT, db=0)

ALPHA = 0.1
GAMMA = 0.99
PUBLISH_EVERY_SEC = 1.0

q_table = q_from_bytes(r.get(Q_KEY))
if q_table is None:
    print("Initializing new Q-table in Redis...")
    q_table = np.zeros(Q_TABLE_SHAPE)
    r.set(Q_KEY, q_to_bytes(q_table))
else:
    print("Found existing Q-table in Redis.")

print("Master learning loop started. Waiting for experiences from slaves...")

updates = 0
dirty = False
last_publish = time.time()

while True:
    packed = r.blpop("experience_queue", timeout=1)

    if packed:
        _, data_bytes = packed
        episode = pickle.loads(data_bytes)  # list of (s, a, r, ns, terminated)

        for state, action, reward, next_state, terminated in episode:
            # state en next_state zijn al discrete sleutels!
            s = state
            ns = next_state

            max_future_q = 0.0 if terminated else np.max(q_table[ns])
            current_q = q_table[s + (action,)]
            q_table[s + (action,)] = current_q + ALPHA * (
                reward + GAMMA * max_future_q - current_q
            )
            updates += 1

        dirty = True

    # Publish the table at most once per second instead of per transition
    if dirty and time.time() - last_publish >= PUBLISH_EVERY_SEC:
        r.set(Q_KEY, q_to_bytes(q_table))
        dirty = False
        last_publish = time.time()
        print(f"Published Q-table ({updates} total updates)")
