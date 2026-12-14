"""New seeds reserved for the prospectively specified eligibility comparison."""
from simulate import run, BURN, DURATION, ProcessPoolExecutor, argparse

CONFIRM = tuple(range(500, 532))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, choices=[1, 2], default=2)
    args = parser.parse_args()
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        list(pool.map(run, [(64, .02, .1, seed, BURN, DURATION, "confirm") for seed in CONFIRM]))
