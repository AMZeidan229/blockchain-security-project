"""Experiment 5: success rate of a 51% (double-spend) attack."""
import csv
import math
import os
import random

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SHARES = [0.10, 0.20, 0.30, 0.40, 0.50, 0.60]  # attacker's mining power q
CONFIRMATIONS = range(1, 7)                    # z
TRIALS = 10_000
GIVE_UP = 50   # attacker stops when this many blocks short of winning
SEED = 457


def attack(q, z, rng):
    """One race. Each new block is the attacker's with probability q."""
    honest = secret = 0
    # phase 1: the victim waits for z confirmations, the attacker mines in secret
    while honest < z:
        if rng.random() < q:
            secret += 1
        else:
            honest += 1
    # phase 2: the attacker needs a STRICTLY longer chain to replace the public one
    deficit = honest + 1 - secret
    while 0 < deficit < GIVE_UP:
        deficit += -1 if rng.random() < q else 1
    return deficit <= 0


def theory(q, z):
    """Exact probability for the same rules, used to check the simulation."""
    p, total, seen = 1 - q, 0.0, 0.0
    for k in range(z + 1):  # k = secret blocks when phase 1 ends
        prob = math.comb(k + z - 1, k) * p ** z * q ** k
        d = z + 1 - k
        if q == p:
            win = (GIVE_UP - d) / GIVE_UP
        else:
            r = q / p
            win = (r ** d - r ** GIVE_UP) / (1 - r ** GIVE_UP)
        total += prob * win
        seen += prob
    return total + (1 - seen)  # k > z: already longer


def main():
    rng = random.Random(SEED)
    rows = []
    for q in SHARES:
        for z in CONFIRMATIONS:
            wins = sum(attack(q, z, rng) for _ in range(TRIALS))
            rows.append({"share": q, "confirmations": z, "trials": TRIALS,
                         "successes": wins, "rate": wins / TRIALS,
                         "theory": theory(q, z)})

    print("success rate in % (rows: attacker share, columns: confirmations)")
    print("share " + "".join(f"{z:>8}" for z in CONFIRMATIONS))
    for q in SHARES:
        rates = [r["rate"] for r in rows if r["share"] == q]
        print(f"{q:>5.0%} " + "".join(f"{100 * x:>8.2f}" for x in rates))
    gap = max(abs(r["rate"] - r["theory"]) for r in rows)
    print(f"largest gap between simulation and theory: {100 * gap:.2f} points")

    os.makedirs("results", exist_ok=True)
    with open("results/e5_raw.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    fig, (left, right) = plt.subplots(1, 2, figsize=(9, 3.5))
    for z in CONFIRMATIONS:
        left.plot([100 * q for q in SHARES],
                  [100 * r["rate"] for r in rows if r["confirmations"] == z],
                  "o-", label=f"z = {z}")
    for q in SHARES:
        right.plot(list(CONFIRMATIONS),
                   [100 * r["rate"] for r in rows if r["share"] == q],
                   "o-", label=f"{q:.0%}")
    left.set_xlabel("attacker share of mining power (%)")
    right.set_xlabel("confirmations")
    for axis in (left, right):
        axis.set_ylabel("attack success (%)")
        axis.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig("results/e5_attack.png", dpi=200)


if __name__ == "__main__":
    main()
