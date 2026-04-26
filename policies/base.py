"""Abstract base class for buffer replacement policies."""

from abc import ABC, abstractmethod


class ReplacementPolicy(ABC):
    def __init__(self, capacity: int):
        if capacity <= 0:
            raise ValueError("Buffer capacity must be positive")
        self.capacity = capacity

    @abstractmethod
    def contains(self, page_id: int) -> bool:
        """Return True if page_id is currently in the buffer."""

    @abstractmethod
    def is_full(self) -> bool:
        """Return True if the buffer has no free slots."""

    @abstractmethod
    def insert(self, page_id: int) -> None:
        """Add page_id to the buffer (caller ensures space is available)."""

    @abstractmethod
    def on_hit(self, page_id: int) -> None:
        """Update internal state when an existing page is accessed."""

    @abstractmethod
    def evict(self) -> int:
        """Remove and return the page selected for eviction."""
