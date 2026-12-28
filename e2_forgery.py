"""Experiment 2: forged and unauthorized entries, naive ledger vs blockchain."""
import copy
import csv
import os

import chain
from naive import NaiveLedger

TRIALS = 100   # per entry type
ENTRIES = ["unsigned", "altered_after_signing", "unauthorized_signer"]


def make_bad_tx(kind, i, instructor, attacker):
    data = f"Student {i}: B"
    if kind == "unsigned":
        tx = chain.make_transaction(*instructor, data)
        del tx["signature"]
    elif kind == "altered_after_signing":
        tx = chain.make_transaction(*instructor, data)
        tx["data"] = f"Student {i}: A+"
    else:  # valid signature, wrong key
        tx = chain.make_transaction(*attacker, f"Student {i}: A+")
    return tx


def submit(blocks, tx):
    """The normal way in: add_block checks the transaction first."""
    try:
        chain.add_block(blocks, [tx])
        return True
    except ValueError:
        return False


def inject(blocks, tx):
    """Attacker skips add_block, mines the block himself and appends it."""
    block = chain.Block(blocks[-1].index + 1, [tx], blocks[-1].hash)
    block.mine(chain.DIFFICULTY)
    return chain.validate_chain(blocks + [block])[0]


def main():
    chain.DIFFICULTY = 2
    instructor = chain.generate_keys()
    attacker = chain.generate_keys()
    chain.ALLOWED_SIGNERS.clear()
    chain.ALLOWED_SIGNERS.add(instructor[1])

    base = [chain.make_genesis_block()]
    good = chain.make_transaction(*instructor, "Student 0: A")
    # sanity check: a legitimate entry must be accepted by both routes
    assert submit(copy.deepcopy(base), good) and inject(base, good)

    rows = []
    for kind in ENTRIES:
        for trial in range(1, TRIALS + 1):
            tx = make_bad_tx(kind, trial, instructor, attacker)

            naive = NaiveLedger()
            student, grade = tx["data"].split(": ")
            naive.add_entry(student, grade)
            accepted = len(naive.entries) == 1 and naive.validate()[0]

            results = (("naive", "submit", accepted),
                       ("blockchain", "submit", submit(copy.deepcopy(base), tx)),
                       ("blockchain", "inject", inject(base, tx)))
            for ledger, route, ok in results:
                rows.append({"ledger": ledger, "route": route, "entry": kind,
                             "trial": trial, "accepted": int(ok)})

    os.makedirs("results", exist_ok=True)
    with open("results/e2_raw.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    print(f"{'ledger':<12}{'route':<8}{'entry':<24}{'accepted':>9}")
    for ledger, route in (("naive", "submit"), ("blockchain", "submit"),
                          ("blockchain", "inject")):
        for kind in ENTRIES:
            sel = [r for r in rows if (r["ledger"], r["route"], r["entry"])
                   == (ledger, route, kind)]
            pct = 100 * sum(r["accepted"] for r in sel) / len(sel)
            print(f"{ledger:<12}{route:<8}{kind:<24}{pct:>8.0f}%")


if __name__ == "__main__":
    main()
