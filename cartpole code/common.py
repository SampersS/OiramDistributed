import numpy as np

STATE_BINS = 10
Q_TABLE_SHAPE = (STATE_BINS,) * 4 + (2,)
Q_KEY = "q_table_v2"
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
