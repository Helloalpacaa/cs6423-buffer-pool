"""FIFO (First-In First-Out) buffer replacement policy."""

from collections import deque
from .base import ReplacementPolicy


class FIFOPolicy(ReplacementPolicy):
    """
    Evicts pages in insertion order, regardless of subsequent accesses.
    Simple to implement but ignores temporal locality.
    """

    def __init__(self, capacity: int):
        super().__init__(capacity)
        self._queue: deque[int] = deque()   # front = oldest (eviction candidate)
        self._pages: set[int] = set()

    def contains(self, page_id: int) -> bool:
        return page_id in self._pages

    def is_full(self) -> bool:
        return len(self._pages) >= self.capacity

    def insert(self, page_id: int) -> None:
        self._queue.append(page_id)
        self._pages.add(page_id)

    def on_hit(self, page_id: int) -> None:
        # FIFO does not update order on access
        pass

    def evict(self) -> int:
        victim = self._queue.popleft()
        self._pages.discard(victim)
        return victim

    def __len__(self) -> int:
        return len(self._pages)
