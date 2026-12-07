import hashlib
import json
import time


class Block:
    def __init__(self, index, transactions, previous_hash, timestamp=None, nonce=0):
        self.index = index
        self.timestamp = timestamp if timestamp is not None else time.time()
        self.transactions = transactions   # for now: a plain string
        self.previous_hash = previous_hash
        self.nonce = nonce
        self.hash = self.compute_hash()

    def compute_hash(self):
        block_data = {
            "index": self.index,
            "timestamp": self.timestamp,
            "transactions": self.transactions,
            "previous_hash": self.previous_hash,
            "nonce": self.nonce,
        }
        block_bytes = json.dumps(block_data, sort_keys=True).encode()
        return hashlib.sha256(block_bytes).hexdigest()


def make_genesis_block():
    return Block(index=0, transactions="genesis", previous_hash="0" * 64)


def add_block(chain, transactions):
    previous = chain[-1]
    new_block = Block(index=previous.index + 1,
                      transactions=transactions,
                      previous_hash=previous.hash)
    chain.append(new_block)
    return new_block


def print_chain(chain):
    for b in chain:
        print(f"Block {b.index}")
        print(f"  previous_hash: {b.previous_hash}")
        print(f"  hash:          {b.hash}")


if __name__ == "__main__":
    chain = [make_genesis_block()]
    add_block(chain, "Student 1: A")
    add_block(chain, "Student 2: B")
    print_chain(chain)

    # Quick tamper experiment
    print("\n--- Tampering with block 1 ---")
    chain[1].transactions = "Student 1: F"
    print("Stored hash:    ", chain[1].hash)
    print("Recomputed hash:", chain[1].compute_hash())
    print("Match?", chain[1].hash == chain[1].compute_hash())
