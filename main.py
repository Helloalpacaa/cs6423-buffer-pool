"""
Entry point — run the simulator from the command line.

Usage examples:
  python main.py --policy LRU --capacity 20 --workload locality
  python main.py --policy FIFO --capacity 10 --workload sequential --trace-length 500
  python main.py --policy CLOCK --capacity 15 --workload random --num-pages 50 --seed 99
"""

import argparse
from buffer_pool import BufferPool
from workload import WORKLOADS


def parse_args():
    p = argparse.ArgumentParser(description="Buffer Pool Simulator")
    p.add_argument(
        "--policy",
        choices=["FIFO", "LRU", "CLOCK"],
        default="LRU",
        help="Replacement policy (default: LRU)",
    )
    p.add_argument(
        "--capacity",
        type=int,
        default=20,
        help="Buffer pool size in pages (default: 20)",
    )
    p.add_argument(
        "--workload",
        choices=list(WORKLOADS.keys()),
        default="locality",
        help="Workload type (default: locality)",
    )
    p.add_argument(
        "--num-pages",
        type=int,
        default=100,
        help="Number of distinct pages in the address space (default: 100)",
    )
    p.add_argument(
        "--trace-length",
        type=int,
        default=1000,
        help="Number of page requests to simulate (default: 1000)",
    )
    p.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed for reproducible workloads (default: 42)",
    )
    return p.parse_args()


def main():
    args = parse_args()

    generator = WORKLOADS[args.workload]
    trace = generator(args.num_pages, args.trace_length, seed=args.seed)

    bp = BufferPool(args.capacity, args.policy)
    stats = bp.run(trace)

    print(f"\nBuffer Pool Simulation")
    print(f"  Policy       : {args.policy}")
    print(f"  Buffer size  : {args.capacity} pages")
    print(f"  Workload     : {args.workload}")
    print(f"  Num pages    : {args.num_pages}")
    print(f"  Trace length : {args.trace_length}")
    print(f"  Seed         : {args.seed}")
    print()
    print(f"  Cache hit rate : {stats.hit_rate:.4f}  ({stats.hit_rate * 100:.2f}%)")
    print(f"  Cache hits     : {stats.hits}")
    print(f"  Cache misses   : {stats.misses}")
    print(f"  Disk reads     : {stats.disk_reads}")
    print(f"  Evictions      : {stats.evictions}")
    print()


if __name__ == "__main__":
    main()
