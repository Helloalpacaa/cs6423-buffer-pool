"""LRU (Least Recently Used) buffer replacement policy."""

from collections import OrderedDict
from .base import ReplacementPolicy


class LRUPolicy(ReplacementPolicy):
    """
    Evicts the page that was accessed least recently.
    Exploits temporal locality; requires updating order on every hit.
    """

    def __init__(self, capacity: int):
        super().__init__(capacity)
        # OrderedDict preserves insertion/move order; LRU end = leftmost key
        self._cache: OrderedDict[int, None] = OrderedDict()

    def contains(self, page_id: int) -> bool:
        return page_id in self._cache

    def is_full(self) -> bool:
        return len(self._cache) >= self.capacity

    def insert(self, page_id: int) -> None:
        # New pages go to the MRU (right) end
        self._cache[page_id] = None

    def on_hit(self, page_id: int) -> None:
        # Move touched page to the MRU end
        self._cache.move_to_end(page_id, last=True)

    def evict(self) -> int:
        # Remove and return the LRU page (leftmost)
        victim, _ = self._cache.popitem(last=False)
        return victim

    def __len__(self) -> int:
        return len(self._cache)
