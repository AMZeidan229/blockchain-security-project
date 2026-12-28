import hashlib
import json
import time

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey, Ed25519PublicKey)
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat

DIFFICULTY = 4  # number of leading zeros required in a block hash
ALLOWED_SIGNERS = set()

# ---------- Step 1: helpers ----------
def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def to_bytes(obj) -> bytes:
    # sort_keys makes the output identical every time for the same data
    return json.dumps(obj, sort_keys=True).encode()


# ---------- Step 2: Merkle root ----------
def merkle_root(transactions):
    if not transactions:
        return sha256_hex(b"")
    level = [sha256_hex(to_bytes(tx)) for tx in transactions]
    while len(level) > 1:
        if len(level) % 2 == 1:
            level.append(level[-1])  # duplicate last hash if odd
        level = [sha256_hex((level[i] + level[i + 1]).encode())
                 for i in range(0, len(level), 2)]
    return level[0]


# ---------- Step 4: signed transactions ----------
def generate_keys():
    private_key = Ed25519PrivateKey.generate()
    public_hex = private_key.public_key().public_bytes(
        Encoding.Raw, PublicFormat.Raw).hex()
    return private_key, public_hex


def make_transaction(private_key, public_hex, data):
    tx = {"sender": public_hex, "data": data, "timestamp": time.time()}
    tx["signature"] = private_key.sign(to_bytes(tx)).hex()
    return tx


def verify_transaction(tx):
    try:
        if tx["sender"] not in ALLOWED_SIGNERS:
            return False  # authentic is not enough: the signer must be authorized
        body = {k: v for k, v in tx.items() if k != "signature"}
        public_key = Ed25519PublicKey.from_public_bytes(bytes.fromhex(tx["sender"]))
        public_key.verify(bytes.fromhex(tx["signature"]), to_bytes(body))
        return True
    except (InvalidSignature, KeyError, ValueError):
        return False


# ---------- Step 3: block with proof-of-work ----------
class Block:
    def __init__(self, index, transactions, previous_hash, timestamp=None, nonce=0):
        self.index = index
        self.timestamp = timestamp if timestamp is not None else time.time()
        self.transactions = transactions
        self.previous_hash = previous_hash
        self.nonce = nonce
        self.merkle_root = merkle_root(transactions)
        self.hash = self.compute_hash()

    def compute_hash(self):
        header = {
            "index": self.index,
            "timestamp": self.timestamp,
            "merkle_root": self.merkle_root,
            "previous_hash": self.previous_hash,
            "nonce": self.nonce,
        }
        return sha256_hex(to_bytes(header))

    def mine(self, difficulty):
        target = "0" * difficulty
        while not self.hash.startswith(target):
            self.nonce += 1
            self.hash = self.compute_hash()


# ---------- Step 5: chain and validation ----------
def make_genesis_block():
    block = Block(0, [], "0" * 64)
    block.mine(DIFFICULTY)
    return block


def add_block(chain, transactions):
    for tx in transactions:
        if not verify_transaction(tx):
            raise ValueError("Rejected: invalid signature")
    previous = chain[-1]
    block = Block(previous.index + 1, transactions, previous.hash)
    block.mine(DIFFICULTY)
    chain.append(block)
    return block


def validate_chain(chain):
    """Returns (True, None, 'ok') or (False, block_index, reason)."""
    for i, block in enumerate(chain):
        if block.merkle_root != merkle_root(block.transactions):
            return False, i, "transactions do not match Merkle root"
        if block.hash != block.compute_hash():
            return False, i, "stored hash does not match block contents"
        if not block.hash.startswith("0" * DIFFICULTY):
            return False, i, "proof-of-work missing"
        if i > 0 and block.previous_hash != chain[i - 1].hash:
            return False, i, "link to previous block is broken"
        for tx in block.transactions:
            if not verify_transaction(tx):
                return False, i, "invalid transaction signature"
    return True, None, "ok"


# ---------- Step 6: demo ----------
if __name__ == "__main__":
    registrar_key, registrar_pub = generate_keys()
    ALLOWED_SIGNERS.add(registrar_pub)

    chain = [make_genesis_block()]
    add_block(chain, [make_transaction(registrar_key, registrar_pub, "Student 1: A")])
    add_block(chain, [make_transaction(registrar_key, registrar_pub, "Student 2: B"),
                      make_transaction(registrar_key, registrar_pub, "Student 3: C")])
    add_block(chain, [make_transaction(registrar_key, registrar_pub, "Student 4: A")])

    print("Clean chain:", validate_chain(chain))

    # Attack 1: edit a grade inside an old block
    chain[1].transactions[0]["data"] = "Student 1: F"
    print("After editing a grade:", validate_chain(chain))

    # Attack 2: entry changed after signing
    attacker_key, attacker_pub = generate_keys()
    forged = make_transaction(attacker_key, attacker_pub, "Student 5: A")
    forged["data"] = "Student 5: A+"
    try:
        add_block(chain, [forged])
    except ValueError as e:
        print("Altered after signing:", e)

    # Attack 3: perfectly valid signature, but not the instructor's key
    unauthorized = make_transaction(attacker_key, attacker_pub, "Student 5: A+")
    print("Signature valid but signer not allowed:", verify_transaction(unauthorized))
