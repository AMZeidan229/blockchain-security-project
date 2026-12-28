"""Experiment 1: tamper detection, naive ledger vs blockchain."""
import copy
import csv
import os
import random

import chain
from naive import NaiveLedger

TRIALS = 100   # per attack, per ledger
LENGTH = 10    # blocks (or naive entries), position 0 included
ATTACKS = ["edit_grade", "edit_timestamp", "replace_hash", "reorder"]


def build_ledgers():
    key, pub = chain.generate_keys()
    chain.ALLOWED_SIGNERS.clear()
    chain.ALLOWED_SIGNERS.add(pub)
    blocks = [chain.make_genesis_block()]
    naive = NaiveLedger()
    naive.add_entry("genesis", "-")
    for i in range(1, LENGTH):
        data = f"Student {i}: B"
        chain.add_block(blocks, [chain.make_transaction(key, pub, data)])
        naive.add_entry(f"Student {i}", "B")
    return blocks, naive


def attack_chain(blocks, attack, i, j):
    if attack == "edit_grade":
        blocks[i].transactions[0]["data"] = f"Student {i}: A+"
    elif attack == "edit_timestamp":
        blocks[i].timestamp -= 86400
    elif attack == "replace_hash":
        fake = chain.sha256_hex(os.urandom(32))
        # keep the leading zeros, so proof-of-work alone cannot expose it
        blocks[i].hash = "0" * chain.DIFFICULTY + fake[chain.DIFFICULTY:]
    elif attack == "reorder":
        blocks[i], blocks[j] = blocks[j], blocks[i]


def attack_naive(naive, attack, i, j):
    entries = naive.entries
    if attack == "edit_grade":
        entries[i]["grade"] = "A+"
    elif attack == "edit_timestamp":
        entries[i]["timestamp"] -= 86400
    elif attack == "replace_hash":
        # the naive ledger has no hashes: a fake one is written and never read
        entries[i]["hash"] = chain.sha256_hex(os.urandom(32))
    elif attack == "reorder":
        entries[i], entries[j] = entries[j], entries[i]


def main():
    random.seed(457)
    chain.DIFFICULTY = 2
    blocks, naive = build_ledgers()
    assert chain.validate_chain(blocks)[0], "clean chain must be valid"

    rows = []
    for attack in ATTACKS:
        for trial in range(1, TRIALS + 1):
            # two different positions, never the genesis block; i is the earlier
            i, j = sorted(random.sample(range(1, LENGTH), 2))
            b, n = copy.deepcopy(blocks), copy.deepcopy(naive)
            attack_chain(b, attack, i, j)
            attack_naive(n, attack, i, j)
            for name, result in (("naive", n.validate()),
                                 ("blockchain", chain.validate_chain(b))):
                ok, where, reason = result
                rows.append({"ledger": name, "attack": attack, "trial": trial,
                             "target": i, "detected": int(not ok),
                             "reported_block": "" if where is None else where,
                             "correct_block": int(where == i), "reason": reason})

    os.makedirs("results", exist_ok=True)
    with open("results/e1_raw.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    print(f"{'ledger':<12}{'attack':<16}{'detected':>10}{'right block':>13}")
    for name in ("naive", "blockchain"):
        for attack in ATTACKS:
            sel = [r for r in rows if r["ledger"] == name and r["attack"] == attack]
            det = 100 * sum(r["detected"] for r in sel) / len(sel)
            loc = 100 * sum(r["correct_block"] for r in sel) / len(sel)
            print(f"{name:<12}{attack:<16}{det:>9.0f}%{loc:>12.0f}%")


if __name__ == "__main__":
    main()
