"""Nodes with the longest-valid-chain rule, and a double-spend demo with real blocks."""
import chain


class Node:
    def __init__(self, name, genesis):
        self.name = name
        self.chain = [genesis]

    def mine(self, transactions):
        chain.add_block(self.chain, transactions)

    def receive(self, other):
        """Adopt another chain only if it is longer, shares our genesis and is valid."""
        if (len(other) > len(self.chain)
                and other[0].hash == self.chain[0].hash
                and chain.validate_chain(other)[0]):
            self.chain = list(other)
            return True
        return False


def records(node):
    return [tx["data"] for block in node.chain for tx in block.transactions]


if __name__ == "__main__":
    chain.DIFFICULTY = 3
    key, pub = chain.generate_keys()
    chain.ALLOWED_SIGNERS.add(pub)

    def signed(data):
        return [chain.make_transaction(key, pub, data)]

    genesis = chain.make_genesis_block()
    honest = Node("honest", genesis)
    observer = Node("observer", genesis)
    attacker = Node("attacker", genesis)

    # public chain: the grade is recorded and gets 2 confirmations
    for data in ("Student 1: F", "Student 2: B"):
        honest.mine(signed(data))
        observer.receive(honest.chain)
    print("Observer before attack:", records(observer))

    # secret chain without the F: reuses another signed entry, needs no key
    public_tx = honest.chain[2].transactions
    attacker.mine(public_tx)
    attacker.mine([])
    attacker.mine([])

    print("Secret chain adopted:", observer.receive(attacker.chain))
    print("Observer after attack:", records(observer))
