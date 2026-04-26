"""CLOCK buffer replacement policy (second-chance approximation of LRU)."""

from .base import ReplacementPolicy


class _Frame:
    __slots__ = ("page_id", "ref_bit")

    def __init__(self, page_id: int):
        self.page_id = page_id
        self.ref_bit = True   # set to 1 on insert


class CLOCKPolicy(ReplacementPolicy):
    """
    Maintains a circular list of frames with reference bits.
    On eviction the hand sweeps the circle:
      - ref_bit=1 → clear to 0 and advance (give a second chance)
      - ref_bit=0 → evict this frame
    """

    def __init__(self, capacity: int):
        super().__init__(capacity)
        self._frames: list[_Frame | None] = [None] * capacity
        self._page_to_slot: dict[int, int] = {}   # page_id → slot index
        self._hand: int = 0                         # clock hand position
        self._size: int = 0

    def contains(self, page_id: int) -> bool:
        return page_id in self._page_to_slot

    def is_full(self) -> bool:
        return self._size >= self.capacity

    def _find_free_slot(self) -> int:
        for i, frame in enumerate(self._frames):
            if frame is None:
                return i
        raise RuntimeError("Buffer is full — call evict() first")

    def insert(self, page_id: int) -> None:
        slot = self._find_free_slot()
        self._frames[slot] = _Frame(page_id)
        self._page_to_slot[page_id] = slot
        self._size += 1

    def on_hit(self, page_id: int) -> None:
        slot = self._page_to_slot[page_id]
        self._frames[slot].ref_bit = True

    def evict(self) -> int:
        while True:
            frame = self._frames[self._hand]
            if frame is None:
                # Empty slot — should not happen when buffer is full, but skip safely
                self._hand = (self._hand + 1) % self.capacity
                continue
            if frame.ref_bit:
                frame.ref_bit = False          # give second chance
                self._hand = (self._hand + 1) % self.capacity
            else:
                victim_id = frame.page_id
                self._frames[self._hand] = None
                del self._page_to_slot[victim_id]
                self._size -= 1
                # Hand stays at evicted slot (next insert will land elsewhere)
                self._hand = (self._hand + 1) % self.capacity
                return victim_id

    def __len__(self) -> int:
        return self._size
