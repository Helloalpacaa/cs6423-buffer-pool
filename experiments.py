"""
Experimental evaluation — reproduces all tables and findings in Section 6.

Run with:  python experiments.py
"""

from buffer_pool import BufferPool
from workload import sequential, random_uniform, locality_heavy

POLICIES = ["FIFO", "LRU", "CLOCK"]
SEED = 42


def simulate(policy_name: str, capacity: int, trace: list[int]):
    bp = BufferPool(capacity, policy_name)
    return bp.run(trace)


# ---------------------------------------------------------------------------
# Section 6.4 — Locality-heavy workload (Table 1)
# ---------------------------------------------------------------------------

def table1_locality(num_pages=100, trace_length=1000, capacity=20):
    print("Table 1: Performance on Locality-Heavy Workload")
    print(f"  buffer_size={capacity}, num_pages={num_pages}, trace_length={trace_length}")
    print(f"  {'Policy':<10} {'Hit Rate':>10} {'Disk Reads':>12} {'Evictions':>12}")
    print("  " + "-" * 46)

    trace = locality_heavy(num_pages, trace_length, seed=SEED)
    for policy in POLICIES:
        s = simulate(policy, capacity, trace)
        print(
            f"  {policy:<10} {s.hit_rate:>10.4f} {s.disk_reads:>12} {s.evictions:>12}"
        )
    print()


# ---------------------------------------------------------------------------
# Section 6.5 — Sequential workload
# ---------------------------------------------------------------------------

def section65_sequential(num_pages=100, trace_length=1000, capacity=20):
    print("Section 6.5: Sequential Workload")
    print(f"  buffer_size={capacity}, num_pages={num_pages}, trace_length={trace_length}")
    print(f"  {'Policy':<10} {'Hit Rate':>10} {'Disk Reads':>12}")
    print("  " + "-" * 34)

    trace = sequential(num_pages, trace_length)
    for policy in POLICIES:
        s = simulate(policy, capacity, trace)
        print(f"  {policy:<10} {s.hit_rate:>10.4f} {s.disk_reads:>12}")
    print()


# ---------------------------------------------------------------------------
# Section 6.6 — Random workload
# ---------------------------------------------------------------------------

def section66_random(num_pages=100, trace_length=1000, capacity=20):
    print("Section 6.6: Random Workload")
    print(f"  buffer_size={capacity}, num_pages={num_pages}, trace_length={trace_length}")
    print(f"  {'Policy':<10} {'Hit Rate':>10} {'Disk Reads':>12}")
    print("  " + "-" * 34)

    trace = random_uniform(num_pages, trace_length, seed=SEED)
    for policy in POLICIES:
        s = simulate(policy, capacity, trace)
        print(f"  {policy:<10} {s.hit_rate:>10.4f} {s.disk_reads:>12}")
    print()


# ---------------------------------------------------------------------------
# Section 6.7 — Impact of buffer pool size (Table 2)
# ---------------------------------------------------------------------------

def table2_buffer_sizes(num_pages=100, trace_length=1000):
    sizes = {"Small": 5, "Medium": 15, "Large": 30}
    print("Table 2: Hit Rate vs Buffer Size (Locality Workload)")
    print(f"  num_pages={num_pages}, trace_length={trace_length}")

    header = f"  {'Policy':<10}" + "".join(f"{label:>10}" for label in sizes)
    print(header)
    print("  " + "-" * (10 + 10 * len(sizes)))

    trace = locality_heavy(num_pages, trace_length, seed=SEED)
    for policy in POLICIES:
        row = f"  {policy:<10}"
        for label, cap in sizes.items():
            s = simulate(policy, cap, trace)
            row += f"{s.hit_rate:>10.4f}"
        print(row)
    print()


# ---------------------------------------------------------------------------
# All workloads side-by-side
# ---------------------------------------------------------------------------

def full_comparison(num_pages=100, trace_length=1000, capacity=20):
    workloads = {
        "Sequential": sequential(num_pages, trace_length),
        "Random":     random_uniform(num_pages, trace_length, seed=SEED),
        "Locality":   locality_heavy(num_pages, trace_length, seed=SEED),
    }

    print("Full Comparison: Hit Rate by Workload and Policy")
    print(f"  buffer_size={capacity}, num_pages={num_pages}, trace_length={trace_length}")
    header = f"  {'Policy':<10}" + "".join(f"{wl:>12}" for wl in workloads)
    print(header)
    print("  " + "-" * (10 + 12 * len(workloads)))

    for policy in POLICIES:
        row = f"  {policy:<10}"
        for wl_name, trace in workloads.items():
            s = simulate(policy, capacity, trace)
            row += f"{s.hit_rate:>12.4f}"
        print(row)
    print()


# ---------------------------------------------------------------------------

if __name__ == "__main__":
    table1_locality()
    section65_sequential()
    section66_random()
    table2_buffer_sizes()
    full_comparison()
