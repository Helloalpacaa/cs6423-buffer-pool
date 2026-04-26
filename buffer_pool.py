"""
Buffer pool simulator for evaluating replacement policies.
"""

from policies.fifo import FIFOPolicy
from policies.lru import LRUPolicy
from policies.clock import CLOCKPolicy


class BufferPoolStats:
    def __init__(self):
        self.hits = 0
        self.misses = 0
        self.disk_reads = 0
        self.evictions = 0

    @property
    def total_requests(self):
        return self.hits + self.misses

    @property
    def hit_rate(self):
        if self.total_requests == 0:
            return 0.0
        return self.hits / self.total_requests

    def __repr__(self):
        return (
            f"BufferPoolStats(hit_rate={self.hit_rate:.4f}, "
            f"hits={self.hits}, misses={self.misses}, "
            f"disk_reads={self.disk_reads}, evictions={self.evictions})"
        )


def make_policy(name, capacity):
    name = name.upper()
    if name == "FIFO":
        return FIFOPolicy(capacity)
    elif name == "LRU":
        return LRUPolicy(capacity)
    elif name == "CLOCK":
        return CLOCKPolicy(capacity)
    else:
        raise ValueError(f"Unknown policy: {name}")


class BufferPool:
    """
    Simulates a database buffer pool with a pluggable replacement policy.

    The pool holds up to `capacity` pages in memory. On each access:
      - if the page is present  → cache hit
      - if the page is absent   → cache miss + disk read; evict if full
    """

    def __init__(self, capacity: int, policy_name: str):
        self.capacity = capacity
        self.policy = make_policy(policy_name, capacity)
        self.stats = BufferPoolStats()

    def access(self, page_id: int) -> bool:
        """Process one page request. Returns True on cache hit."""
        if self.policy.contains(page_id):
            self.stats.hits += 1
            self.policy.on_hit(page_id)
            return True

        # Cache miss
        self.stats.misses += 1
        self.stats.disk_reads += 1

        if self.policy.is_full():
            self.policy.evict()
            self.stats.evictions += 1

        self.policy.insert(page_id)
        return False

    def run(self, trace: list[int]) -> BufferPoolStats:
        """Process an entire page access trace and return statistics."""
        for page_id in trace:
            self.access(page_id)
        return self.stats

    def reset(self):
        self.policy = make_policy(type(self.policy).__name__.replace("Policy", ""), self.capacity)
        self.stats = BufferPoolStats()
