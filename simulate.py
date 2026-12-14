"""Generate trajectories. Run before analyze.py. No network or GPU needed."""
from flow import run
from concurrent.futures import ProcessPoolExecutor
import argparse

BURN = 150
DURATION = 500
FIT = tuple(range(100, 106))
TEST = tuple(range(200, 210))
FORCING = (0., .10)


def jobs():
    for seed in FIT:
        yield (64, .02, 0., seed, BURN, DURATION, "fit")
    for seed in TEST:
        for eps in FORCING:
            yield (64, .02, eps, seed, BURN, DURATION, "test")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, choices=[1, 2], default=2)
    parser.add_argument("--split", choices=["fit", "test", "all", "pilot"], default="all")
    args = parser.parse_args()
    planned = [j for j in jobs() if j[-1] == args.split or args.split == "all"]
    if args.split in ("all", "pilot"):
        planned.insert(0, (64, .02, 0., 7, 80, 120, "pilot"))
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        list(pool.map(run, planned))
