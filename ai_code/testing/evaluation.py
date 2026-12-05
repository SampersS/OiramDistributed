#dit bestand werkt zoals player, maar voert de game een paar keer snel uit, daarna heb je een evaluatie van hoe goed de training ging.
#scores opgerakeld, gemiddelde en worst case wordt berekend, volgens gemini is de maximale score 500 en 450 halen is al zeer goed.
#output: score wordt uitgevoerd naar de terminal, en wordt ook geschreven naar een bestand om er later grafieken mee te kunnen maken.
#als de rekenkracht verhoogt zal de training per tijdseenheid ook naar boven moeten gaan
#dit bestand zal dan periodisch worden uitgevoerd
import csv
import os
from datetime import datetime
import gymnasium as gym
import numpy as np
import redis
from common import discretize_state, q_from_bytes, Q_TABLE_SHAPE, Q_KEY

PI_ONE_IP = "192.168.137.155"
r = redis.Redis(host=PI_ONE_IP, port=6379, decode_responses=False)

# Initialiseer de omgeving zonder render_mode voor maximale snelheid
env = gym.make("CartPole-v1")

NUM_EVAL_EPISODES = 20
LOG_FILE = "evaluation_metrics.csv"

# Haal de meest recente Q-table op uit Redis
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
        action = int(np.argmax(q_table[state_idx]))

        observation, reward, terminated, truncated, info = env.step(action)
        total_reward += reward
        done = terminated or truncated

    scores.append(total_reward)

env.close()

# Bereken statistieken
mean_score = np.mean(scores)
worst_score = np.min(scores)
max_score = np.max(scores)
timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

# Terminal output op 1 lijn
print(f"[{timestamp}] Evaluatie - Gemiddeld: {mean_score:.2f} | Worst-case: {worst_score} | Max: {max_score}")

# Schrijf de data weg naar het CSV-bestand
file_exists = os.path.isfile(LOG_FILE)
with open(LOG_FILE, mode="a", newline="") as f:
    writer = csv.writer(f)
    if not file_exists:
        writer.writerow(["timestamp", "mean_score", "worst_score", "max_score"])
    writer.writerow([timestamp, mean_score, worst_score, max_score])