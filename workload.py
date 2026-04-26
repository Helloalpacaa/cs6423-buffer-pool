"""
Synthetic workload generators for buffer pool experiments.
"""

import random


def sequential(num_pages: int, trace_length: int, seed: int = 42) -> list[int]:
    """
    Pages accessed in increasing order, wrapping around.
    Models full-table scans where the working set exceeds the buffer.
    """
    rng = random.Random(seed)
    _ = rng  # seed kept for API consistency; sequential is deterministic
    return [i % num_pages for i in range(trace_length)]


def random_uniform(num_pages: int, trace_length: int, seed: int = 42) -> list[int]:
    """
    Pages chosen uniformly at random — no locality.
    Models unpredictable access patterns.
    """
    rng = random.Random(seed)
    return [rng.randint(0, num_pages - 1) for _ in range(trace_length)]


def locality_heavy(
    num_pages: int,
    trace_length: int,
    hot_fraction: float = 0.2,
    hot_probability: float = 0.8,
    seed: int = 42,
) -> list[int]:
    """
    A small subset of 'hot' pages is accessed with high probability.
    Models realistic OLTP workloads with frequently-read index/data pages.

    Parameters
    ----------
    hot_fraction   : fraction of the page space treated as hot (default 20 %)
    hot_probability: probability that a given request targets a hot page (default 80 %)
    """
    rng = random.Random(seed)
    hot_count = max(1, int(num_pages * hot_fraction))
    hot_pages = list(range(hot_count))
    cold_pages = list(range(hot_count, num_pages))

    trace = []
    for _ in range(trace_length):
        if rng.random() < hot_probability:
            trace.append(rng.choice(hot_pages))
        else:
            if cold_pages:
                trace.append(rng.choice(cold_pages))
            else:
                trace.append(rng.choice(hot_pages))
    return trace


WORKLOADS = {
    "sequential": sequential,
    "random": random_uniform,
    "locality": locality_heavy,
}
