import gymnasium as gym
import redis
import numpy as np
import pickle  # <-- 1. Importeer pickle

#PI_ONE_IP = "192.168.137.218"
PI_ONE_IP = "localhost"

r = redis.Redis(host=PI_ONE_IP, port=6379, decode_responses=False)

env = gym.make("CartPole-v1")

print("Worker started. Collecting experiences...")

for episode in range(100):
    observation, info = env.reset()
    done = False
    episode_data = []

    while not done:
        action = env.action_space.sample() 
        next_observation, reward, terminated, truncated, info = env.step(action)

        # Track experience
        episode_data.append((observation, action, reward))
        observation = next_observation
        done = terminated or truncated

    # 2. Gebruik pickle.dumps() in plaats van numpy tobytes()
    serialized_data = pickle.dumps(episode_data)
    r.rpush("experience_queue", serialized_data)

    print(f"Pushed episode {episode} data to Pi #1")

env.close()
