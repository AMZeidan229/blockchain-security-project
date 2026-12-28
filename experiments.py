import time
import statistics
import chain
from chain import *


def mining_time(difficulty, runs=30):
    chain.DIFFICULTY = difficulty
    key, pub = generate_keys()
    times = []
    if difficulty == 5: runs = 10
    for _ in range(runs):
        tx = [make_transaction(key, pub, "Student 1: A")]
        block = Block(1, tx, "0" * 64)
        start = time.perf_counter()
        block.mine(difficulty)
        times.append(time.perf_counter() - start)
    return statistics.mean(times), statistics.stdev(times), runs


def tamper_detection(trials=100):
    chain.DIFFICULTY = 2
    key, pub = generate_keys()
    chain.ALLOWED_SIGNERS.add(pub)
    detected = 0
    for i in range(trials):
        c = [make_genesis_block()]
        add_block(c, [make_transaction(key, pub, f"Student {i}: A")])
        add_block(c, [make_transaction(key, pub, f"Student {i}: B")])
        c[1].transactions[0]["data"] = f"Student {i}: F"
        ok, _, _ = validate_chain(c)
        if not ok:
            detected += 1
    return detected, trials


if __name__ == "__main__":
    for d in (1, 2, 3, 4, 5):
        m, s, r = mining_time(d)
        print(f"difficulty {d}: Runs: {r},  mean {m:.4f}s, stdev {s:.4f}s")
    print("tamper detection:", tamper_detection())
