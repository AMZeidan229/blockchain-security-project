"""Experiment 3: cost of proof-of-work at difficulties 1 to 5."""
import argparse
import csv
import os
import statistics
import time

import matplotlib
matplotlib.use("Agg")  # save the graph to a file, no window needed
import matplotlib.pyplot as plt

import chain


def mine_once(key, pub, difficulty):
    tx = [chain.make_transaction(key, pub, "Student 1: A")]
    block = chain.Block(1, tx, "0" * 64)  # new timestamp, so a new puzzle
    start = time.perf_counter()
    block.mine(difficulty)
    seconds = time.perf_counter() - start
    return block.nonce + 1, seconds       # nonce starts at 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", type=int, default=100, help="difficulties 1-4")
    parser.add_argument("--runs5", type=int, default=50, help="difficulty 5")
    args = parser.parse_args()

    key, pub = chain.generate_keys()
    raw, summary = [], []
    print(f"{'d':<3}{'runs':>5}{'mean s':>11}{'stdev s':>11}"
          f"{'mean attempts':>15}{'16^d':>10}{'ratio':>7}")
    for d in range(1, 6):
        runs = args.runs5 if d == 5 else args.runs
        results = [mine_once(key, pub, d) for _ in range(runs)]
        raw += [{"difficulty": d, "run": r, "attempts": a, "seconds": s}
                for r, (a, s) in enumerate(results, 1)]
        attempts = [a for a, _ in results]
        times = [s for _, s in results]
        row = {"difficulty": d, "runs": runs,
               "mean_seconds": statistics.mean(times),
               "stdev_seconds": statistics.stdev(times),
               "mean_attempts": statistics.mean(attempts),
               "expected_attempts": 16 ** d,
               "ratio": statistics.mean(attempts) / 16 ** d}
        summary.append(row)
        print(f"{d:<3}{runs:>5}{row['mean_seconds']:>11.5f}"
              f"{row['stdev_seconds']:>11.5f}{row['mean_attempts']:>15.0f}"
              f"{16 ** d:>10}{row['ratio']:>7.2f}", flush=True)

    os.makedirs("results", exist_ok=True)
    for path, rows in (("results/e3_raw.csv", raw),
                       ("results/e3_summary.csv", summary)):
        with open(path, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)

    levels = [r["difficulty"] for r in summary]
    fig, (left, right) = plt.subplots(1, 2, figsize=(9, 3.5))
    left.plot(levels, [r["mean_attempts"] for r in summary], "o-", label="measured")
    left.plot(levels, [16 ** d for d in levels], "--", label="theory $16^d$")
    left.set_ylabel("mean nonce attempts")
    left.legend()
    right.plot(levels, [r["mean_seconds"] for r in summary], "o-")
    right.set_ylabel("mean mining time (s)")
    for axis in (left, right):
        axis.set_yscale("log")  # exponential growth shows as a straight line
        axis.set_xlabel("difficulty (leading hex zeros)")
        axis.set_xticks(levels)
    fig.tight_layout()
    fig.savefig("results/e3_mining.png", dpi=200)


if __name__ == "__main__":
    main()
