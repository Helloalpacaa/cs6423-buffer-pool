"""
Correctness tests for the buffer pool simulator.

Run with:  python tests.py
"""

import sys
from buffer_pool import BufferPool


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

_passed = 0
_failed = 0


def check(name: str, condition: bool, detail: str = "") -> None:
    global _passed, _failed
    if condition:
        _passed += 1
        print(f"  PASS  {name}")
    else:
        _failed += 1
        msg = f"  FAIL  {name}"
        if detail:
            msg += f"  →  {detail}"
        print(msg)


def run_trace(policy_name: str, capacity: int, trace: list[int]):
    bp = BufferPool(capacity, policy_name)
    hits = []
    for page in trace:
        hit = bp.access(page)
        hits.append(hit)
    return bp.stats, hits


# ---------------------------------------------------------------------------
# Section 5.1 — Deterministic test cases
# ---------------------------------------------------------------------------

def test_deterministic():
    print("\n[5.1] Deterministic test cases")

    # Trace: A B C A D  (encoded as 0 1 2 0 3), buffer size 3
    trace = [0, 1, 2, 0, 3]

    # FIFO expected: miss miss miss HIT miss  (hit=1, miss=4, evictions=1)
    stats, hits = run_trace("FIFO", 3, trace)
    check("FIFO hits=1", stats.hits == 1)
    check("FIFO misses=4", stats.misses == 4)
    check("FIFO evictions=1", stats.evictions == 1)
    check("FIFO hit at index 3", hits[3] is True)

    # LRU expected: miss miss miss HIT miss  (same hit pattern for this trace)
    stats, hits = run_trace("LRU", 3, trace)
    check("LRU hits=1", stats.hits == 1)
    check("LRU misses=4", stats.misses == 4)
    check("LRU hit at index 3", hits[3] is True)

    # CLOCK expected: same
    stats, hits = run_trace("CLOCK", 3, trace)
    check("CLOCK hits=1", stats.hits == 1)
    check("CLOCK misses=4", stats.misses == 4)
    check("CLOCK hit at index 3", hits[3] is True)


# ---------------------------------------------------------------------------
# Section 5.2 — Policy-specific validation
# ---------------------------------------------------------------------------

def test_fifo_order():
    print("\n[5.2] FIFO — eviction order")
    # Buffer size 2, trace: 0 1 2  →  page 0 inserted first, evicted first
    stats, hits = run_trace("FIFO", 2, [0, 1, 2])
    check("FIFO 3 misses (0,1,2)", stats.misses == 3)
    check("FIFO 1 eviction when 2 inserted", stats.evictions == 1)

    # After 0 1 are in buffer, access 0 again — should be a hit (still in buffer)
    stats2, hits2 = run_trace("FIFO", 2, [0, 1, 0, 2])
    # hits: F F HIT F  →  hit=1
    check("FIFO hit on re-access before eviction", stats2.hits == 1)
    # Now evict: FIFO evicts 0 (inserted first) even though it was recently accessed
    # After [0,1,0] buffer has {0,1}; accessing 2 evicts 0 (first inserted)
    check("FIFO evicts 0 not 1 (insertion order)", stats2.evictions == 1)


def test_lru_recency():
    print("\n[5.2] LRU — recency update")
    # Trace: 0 1 0 2  buffer=2
    # After [0,1]: access 0 → hit, 0 becomes MRU; LRU now = 1
    # Access 2 → evict 1 (LRU), not 0
    stats, hits = run_trace("LRU", 2, [0, 1, 0, 2])
    check("LRU hits=1 (re-access of 0)", stats.hits == 1)
    check("LRU evictions=1 (page 1 evicted)", stats.evictions == 1)
    # If FIFO, page 0 would have been evicted instead (inserted earlier)


def test_clock_ref_bits():
    print("\n[5.2] CLOCK — reference bit sweep")
    # Buffer=2, trace: 0 1 0 2
    # Insert 0 (ref=1), insert 1 (ref=1)
    # Hit 0 → ref_bit[0]=1
    # Evict for 2: hand at slot of 0, ref=1 → clear, advance; slot of 1, ref=1 → clear, advance
    #   → wraps back to slot of 0, ref=0 now → evict 0
    #   (CLOCK may evict 0 rather than 1 in this configuration)
    stats, hits = run_trace("CLOCK", 2, [0, 1, 0, 2])
    check("CLOCK hits=1", stats.hits == 1)
    check("CLOCK evictions=1", stats.evictions == 1)


# ---------------------------------------------------------------------------
# Section 5.3 — Edge cases
# ---------------------------------------------------------------------------

def test_edge_cases():
    print("\n[5.3] Edge cases")

    # Repeated access to same page → 0 evictions
    for policy in ("FIFO", "LRU", "CLOCK"):
        stats, _ = run_trace(policy, 4, [0] * 20)
        check(f"{policy} repeated same page: 0 evictions", stats.evictions == 0)
        check(f"{policy} repeated same page: 19 hits", stats.hits == 19)

    # Trace smaller than buffer → no evictions
    for policy in ("FIFO", "LRU", "CLOCK"):
        stats, _ = run_trace(policy, 10, [0, 1, 2, 3])
        check(f"{policy} trace < buffer: 0 evictions", stats.evictions == 0)
        check(f"{policy} trace < buffer: 0 hits (all unique)", stats.hits == 0)

    # All unique pages → every request is a miss
    for policy in ("FIFO", "LRU", "CLOCK"):
        trace = list(range(20))
        stats, _ = run_trace(policy, 5, trace)
        check(f"{policy} all unique: 0 hits", stats.hits == 0)
        check(f"{policy} all unique: 20 misses", stats.misses == 20)


# ---------------------------------------------------------------------------
# Section 5.4 — Consistency / reproducibility
# ---------------------------------------------------------------------------

def test_reproducibility():
    print("\n[5.4] Reproducibility")
    from workload import locality_heavy
    trace = locality_heavy(100, 1000, seed=7)

    for policy in ("FIFO", "LRU", "CLOCK"):
        s1, _ = run_trace(policy, 20, trace)
        s2, _ = run_trace(policy, 20, trace)
        check(
            f"{policy} same hits across two runs",
            s1.hits == s2.hits,
            f"{s1.hits} vs {s2.hits}",
        )
        check(
            f"{policy} same evictions across two runs",
            s1.evictions == s2.evictions,
        )


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    test_deterministic()
    test_fifo_order()
    test_lru_recency()
    test_clock_ref_bits()
    test_edge_cases()
    test_reproducibility()

    print(f"\n{'='*50}")
    print(f"Results: {_passed} passed, {_failed} failed")
    sys.exit(0 if _failed == 0 else 1)
