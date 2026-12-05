import time
import gymnasium as gym
import numpy as np
import redis
from common import discretize_state, q_from_bytes, Q_TABLE_SHAPE, Q_KEY

PI_ONE_IP = "localhost"
r = redis.Redis(host=PI_ONE_IP, port=6379, decode_responses=False)

# Initialize environment with visualization enabled
env = gym.make("CartPole-v1", render_mode="human")

print("Starting evaluation player...")

while True:
    # Fetch the latest Q-table from Redis
    raw = r.get(Q_KEY)
    q_table = q_from_bytes(raw) if raw else np.zeros(Q_TABLE_SHAPE)

    observation, info = env.reset()
    done = False
    total_reward = 0

    while not done:
        # Exploit the Q-table (no epsilon greedy exploration)
        state_idx = discretize_state(observation)
        action = int(np.argmax(q_table[state_idx]))

        observation, reward, terminated, truncated, info = env.step(action)
        total_reward += reward
        done = terminated or truncated

    print(f"Episode finished with total reward: {total_reward}")
    time.sleep(0.5)  # Brief pause between evaluation episodes

env.close()
