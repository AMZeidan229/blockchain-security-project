"""Experiment 4: cost of validation against chain length."""
import csv
import os
import statistics
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import chain

LENGTHS = [10, 50, 100, 500]  # blocks, genesis included
REPEATS = 30                  # validations timed per chain
DIFFICULTY = 3


def build_chain(length, key, pub):
    """Return the chain and the time it took to mine it."""
    start = time.perf_counter()
    blocks = [chain.make_genesis_block()]
    for i in range(1, length):
        tx = chain.make_transaction(key, pub, f"Student {i}: A")
        chain.add_block(blocks, [tx])
    return blocks, time.perf_counter() - start


def main():
    chain.DIFFICULTY = DIFFICULTY
    key, pub = chain.generate_keys()
    chain.ALLOWED_SIGNERS.add(pub)

    raw, summary = [], []
    print(f"{'blocks':>6}{'validate ms':>13}{'stdev ms':>10}{'mine s':>9}{'mine/validate':>15}")
    for length in LENGTHS:
        blocks, mining = build_chain(length, key, pub)
        times = []
        for run in range(1, REPEATS + 1):
            start = time.perf_counter()
            ok, _, _ = chain.validate_chain(blocks)
            times.append(time.perf_counter() - start)
            assert ok, "clean chain must be valid"
            raw.append({"blocks": length, "run": run, "seconds": times[-1]})
        mean = statistics.mean(times)
        summary.append({"blocks": length, "mean_validation_s": mean,
                        "stdev_validation_s": statistics.stdev(times),
                        "mining_s": mining, "mining_over_validation": mining / mean})
        print(f"{length:>6}{mean * 1000:>13.2f}{statistics.stdev(times) * 1000:>10.2f}"
              f"{mining:>9.2f}{mining / mean:>15.0f}", flush=True)

    # straight-line fit: R^2 close to 1 means the growth is linear
    xs = [r["blocks"] for r in summary]
    ys = [r["mean_validation_s"] for r in summary]
    slope, intercept = statistics.linear_regression(xs, ys)
    r2 = statistics.correlation(xs, ys) ** 2
    print(f"fit: {slope * 1000:.4f} ms per block, R^2 = {r2:.4f}")

    os.makedirs("results", exist_ok=True)
    for path, rows in (("results/e4_raw.csv", raw),
                       ("results/e4_summary.csv", summary)):
        with open(path, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)

    fig, (left, right) = plt.subplots(1, 2, figsize=(9, 3.5))
    left.plot(xs, [y * 1000 for y in ys], "o", label="measured")
    left.plot(xs, [(slope * x + intercept) * 1000 for x in xs], "--",
              label=f"linear fit ($R^2$ = {r2:.3f})")
    left.set_ylabel("validation time (ms)")
    right.plot(xs, ys, "o-", label="validate")
    right.plot(xs, [r["mining_s"] for r in summary], "s-", label="mine")
    right.set_yscale("log")
    right.set_ylabel("time (s)")
    for axis in (left, right):
        axis.set_xlabel("chain length (blocks)")
        axis.legend()
    fig.tight_layout()
    fig.savefig("results/e4_validation.png", dpi=200)


if __name__ == "__main__":
    main()
