import pickle
import gymnasium as gym
import numpy as np
import redis
from common import MASTER_IP, REDIS_PORT, Q_KEY, Q_TABLE_SHAPE, discretize_state, q_from_bytes

r = redis.Redis(host=MASTER_IP, port=REDIS_PORT, decode_responses=False)
env = gym.make("CartPole-v1")

EPS_START, EPS_MIN, EPS_DECAY_EPISODES = 1.0, 0.05, 2000
N_EPISODES = 2000


def fetch_q():
    q = q_from_bytes(r.get(Q_KEY))
    return q if q is not None else np.zeros(Q_TABLE_SHAPE)

print("Worker started. Collecting experiences...")

for _ in range(N_EPISODES):
    q_table = fetch_q()  # latest policy from the master

    # Global episode counter shared by all slaves -> shared epsilon schedule
    global_ep = r.incr("episode_counter")
    epsilon = max(EPS_MIN, EPS_START - (EPS_START - EPS_MIN) * global_ep / EPS_DECAY_EPISODES)

    observation, info = env.reset()
    done = False
    episode_data = []
    total_reward = 0

    while not done:
        if np.random.rand() < epsilon:
            action = env.action_space.sample()
        else:
            action = int(np.argmax(q_table[discretize_state(observation)]))

        next_obs, reward, terminated, truncated, info = env.step(action)

        # Only `terminated` is a true terminal state; truncated is a time limit
        episode_data.append((observation, action, reward, next_obs, terminated))
        total_reward += reward
        observation = next_obs
        done = terminated or truncated

    r.rpush("experience_queue", pickle.dumps(episode_data))
    print(f"Episode {global_ep}: reward={total_reward:.0f}, eps={epsilon:.2f}")

env.close()
