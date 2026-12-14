"""Obtain independent replicates and a small resolution check."""
from simulate import run, BURN, DURATION, ProcessPoolExecutor, argparse

NEW = tuple(range(300, 348))
FINE = NEW[:4]


def jobs():
    for seed in NEW:
        yield 64, .02, .1, seed, BURN, DURATION, "rep"
    for seed in FINE:
        yield 96, .01, .1, seed, BURN, DURATION, "fine"


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--workers", type=int, choices=[1, 2], default=2)
    p.add_argument("--split", choices=["rep", "fine", "all"], default="all")
    args = p.parse_args()
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        list(pool.map(run, [j for j in jobs() if args.split in ("all", j[-1])]))
