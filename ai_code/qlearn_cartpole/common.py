import json
import os
import numpy as np
import gymnasium as gym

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

STATE_BINS = 10
Q_TABLE_SHAPE = (STATE_BINS,) * 4 + (2,)
BOUNDS = [(-2.4, 2.4), (-3.0, 3.0), (-0.21, 0.21), (-3.5, 3.5)]
EDGES = [np.linspace(lo, hi, STATE_BINS - 1) for lo, hi in BOUNDS]

Q_DTYPE = np.dtype("<f8")
Q_NBYTES = int(np.prod(Q_TABLE_SHAPE)) * Q_DTYPE.itemsize

def discretize_state(state):
    """np.digitize with 9 edges gives 0..9 -> exactly 10 bins."""
    return tuple(
        int(np.clip(np.digitize(v, e), 0, STATE_BINS - 1))
        for v, e in zip(state, EDGES)
    )


def q_to_bytes(q):
    return q.astype(np.float64).tobytes()


def q_from_bytes(b):
    """Returns the Q-table, or None if the data is missing/wrong size."""
    if not b or len(b) != Q_NBYTES:
        return None
    return np.frombuffer(b, dtype=Q_DTYPE).reshape(Q_TABLE_SHAPE).copy()

def create_env():
    return gym.make("CartPole-v1")

def get_n_actions(env):
    return env.action_space.n
