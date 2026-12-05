#dit bestand werkt zoals player, maar voert de game een paar keer snel uit, daarna heb je een evaluatie van hoe goed de training ging.
#scores opgerakeld, gemiddelde en worst case wordt berekend, volgens gemini is de maximale score 500 en 450 halen is al zeer goed.
#output: score wordt uitgevoerd naar de terminal, en wordt ook geschreven naar een bestand om er later grafieken mee te kunnen maken.
#als de rekenkracht verhoogt zal de training per tijdseenheid ook naar boven moeten gaan.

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
EVAL_PERIOD_MINUTES = config.get("eval_period_minutes")
EVAL_EPISODES = config.get("eval_episodes")
RUN_FOLDER = config.get("run_folder")

# Voeg deze map toe aan Python's zoekpad (als hij er nog niet tussen staat)
common_map_pad = "../"+RUN_FOLDER
if common_map_pad not in sys.path:
    sys.path.append(common_map_pad)

# Importeer nu ook ENV_NAME uit common zodat deze altijd overeenkomt met de training
from common import discretize_state, q_from_bytes, Q_TABLE_SHAPE, Q_KEY, ENV_NAME

r = redis.Redis(host=MASTER_IP, port=REDIS_PORT, decode_responses=False)

# Initialiseer de omgeving dynamisch op basis van common.py i.p.v. hardcoded
env = gym.make(ENV_NAME)

NUM_EVAL_EPISODES = EVAL_EPISODES
next_execution_time = time.perf_counter()
while True:
    #timing
    now = time.perf_counter()
    sleep_time = next_execution_time - now
    if sleep_time > 0:
        time.sleep(sleep_time)
    else:
        next_execution_time = now
    next_execution_time += 60*EVAL_PERIOD_MINUTES


    raw = r.get(Q_KEY)
    q_table = q_from_bytes(raw) if raw else np.zeros(Q_TABLE_SHAPE)

    scores = []

    # Voer de evaluatie-episodes snel achter elkaar uit
    for _ in range(NUM_EVAL_EPISODES):
        observation, info = env.reset()
        done = False
        total_reward = 0

        while not done:
            state_idx = discretize_state(observation)
            
            # Veiligheidshandling: controleer of de discrete staat binnen de Q-table valt
            try:
                action = int(np.argmax(q_table[state_idx]))
            except IndexError:
                # Fallback als een staat buiten de grenzen valt door extreme observaties
                action = env.action_space.sample()

            observation, reward, terminated, truncated, info = env.step(action)
            total_reward += reward
            done = terminated or truncated

        scores.append(total_reward)

    # Bereken statistieken
    mean_score = np.mean(scores)
    worst_score = np.min(scores)
    max_score = np.max(scores)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Terminal output op 1 lijn
    print(f"[{timestamp}] Evaluatie ({ENV_NAME}) - Gemiddeld: {mean_score:.2f} | Worst-case: {worst_score} | Max: {max_score}")

    # Schrijf de data weg naar het CSV-bestand
    file_exists = os.path.isfile(LOG_FILE)
    with open(LOG_FILE, mode="a", newline="") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["timestamp", "mean_score", "worst_score", "max_score"])
        writer.writerow([timestamp, mean_score, worst_score, max_score])

env.close()