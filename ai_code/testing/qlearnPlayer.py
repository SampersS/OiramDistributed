import csv
import os
from datetime import datetime
import gymnasium as gym
import numpy as np
import redis
import json
import sys
import time

CONFIG_PATH = "../init/config.json"
if os.path.exists(CONFIG_PATH):
    with open(CONFIG_PATH, "r") as f:
        config = json.load(f)
else:
    config = {}

MASTER_IP = config.get("master_ip")
REDIS_PORT = config.get("redis_port")
Q_KEY = config.get("q_key")
LOG_FILE = config.get("log_file")
EVAL_PERIOD_SECONDS = config.get("eval_period_seconds")
EVAL_EPISODES = config.get("eval_episodes")
RUN_FOLDER = config.get("run_folder")

# Voeg deze map toe aan Python's zoekpad (als hij er nog niet tussen staat)
common_map_pad = "../"+RUN_FOLDER
if common_map_pad not in sys.path:
    sys.path.append(common_map_pad)

# Importeer nu ook ENV_NAME uit common zodat deze altijd overeenkomt met de training
from common import discretize_state, q_from_bytes, Q_TABLE_SHAPE, create_env
env = gym.make("CartPole-v1", render_mode="human")
r = redis.Redis(host=MASTER_IP, port=REDIS_PORT, decode_responses=False)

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
