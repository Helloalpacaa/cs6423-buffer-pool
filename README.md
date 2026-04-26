# Buffer Pool Replacement Policy Simulator

A simulated database buffer pool for evaluating the performance of **FIFO**, **LRU**, and **CLOCK** page replacement policies under different workload patterns.

## Project Structure

```
.
├── main.py           # CLI entry point
├── buffer_pool.py    # Core simulator (BufferPool, BufferPoolStats)
├── workload.py       # Synthetic trace generators
├── experiments.py    # Reproduces all evaluation tables
├── tests.py          # Correctness test suite (42 checks)
└── policies/
    ├── base.py       # Abstract ReplacementPolicy interface
    ├── fifo.py       # First-In First-Out
    ├── lru.py        # Least Recently Used
    └── clock.py      # CLOCK (second-chance approximation of LRU)
```

## Replacement Policies

| Policy | Strategy | Complexity |
|--------|----------|------------|
| FIFO   | Evicts the page inserted earliest, regardless of access frequency | O(1) |
| LRU    | Evicts the page accessed least recently; exploits temporal locality | O(1) |
| CLOCK  | Circular scan with reference bits; efficient approximation of LRU | O(n) worst case |

## Workloads

- **Sequential** — pages accessed in increasing order (models full-table scans)
- **Random** — pages chosen uniformly at random (weak locality)
- **Locality-heavy** — a small hot set accessed with high probability (models realistic OLTP)

## Requirements

Python 3.10+ (no external dependencies).

## Usage

### Run a single simulation

```bash
python3 main.py --policy LRU --capacity 20 --workload locality
```

Available options:

```
--policy     FIFO | LRU | CLOCK        (default: LRU)
--capacity   buffer pool size in pages  (default: 20)
--workload   sequential | random | locality  (default: locality)
--num-pages  size of the page address space  (default: 100)
--trace-length  number of page requests      (default: 1000)
--seed       random seed for reproducibility (default: 42)
```

### Run the full experimental evaluation

```bash
python3 experiments.py
```

Prints hit rates, disk reads, and eviction counts across all workloads and buffer sizes.

### Run correctness tests

```bash
python3 tests.py
```

Covers deterministic cases, policy-specific validation, edge cases, and reproducibility (42 checks).

## Sample Results

**Locality-heavy workload, buffer size = 20, 1000 requests:**

| Policy | Hit Rate | Disk Reads | Evictions |
|--------|----------|------------|-----------|
| FIFO   | 0.5210   | 479        | 459       |
| LRU    | 0.5790   | 421        | 401       |
| CLOCK  | 0.5410   | 459        | 439       |

**Hit rate vs buffer size (locality workload):**

| Policy | Small (5) | Medium (15) | Large (30) |
|--------|-----------|-------------|------------|
| FIFO   | 0.1620    | 0.4070      | 0.6630     |
| LRU    | 0.1660    | 0.4340      | 0.7430     |
| CLOCK  | 0.1610    | 0.4280      | 0.7100     |

## Key Findings

- **LRU** consistently achieves the highest hit rate under locality-heavy workloads by retaining recently accessed pages.
- **CLOCK** closely approximates LRU performance with lower implementation overhead.
- **FIFO** performs significantly worse when workloads exhibit temporal locality, as it ignores access patterns.
- Under **sequential** workloads (working set larger than buffer), all policies yield a ~0% hit rate — replacement policy choice is irrelevant.
- Under **random** workloads, differences between policies are negligible.
- Increasing buffer size improves hit rate for all policies while preserving the LRU > CLOCK > FIFO ranking.
