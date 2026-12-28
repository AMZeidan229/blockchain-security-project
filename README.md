# Build and Break a Blockchain: ECE457 Grades Ledger

Course project for **ECE 457 (Computer and Network Security), Fall 2026**, Topic 10: *Build and break a blockchain*.

We build a small blockchain that records course grades as a tamper-evident ledger, compare it with a naive ledger, and then attack it to measure what the design does and does not protect.

> **Ethics:** everything runs inside an isolated virtual machine with dummy student data. Nothing here targets a real system, network or person.

## Repository contents

| File | Purpose |
|---|---|
| `chain.py` | Blockchain: Merkle root, signed transactions, allowed-signer check, proof-of-work, chain validation, attack demo |
| `naive.py` | Baseline: a plain list of grades with no protection |
| `nodes.py` | Nodes with the longest-valid-chain rule and a chain-rewrite demo |
| `e1_tamper.py` | E1: tamper detection |
| `e2_forgery.py` | E2: forged and unauthorized entries |
| `e3_mining.py` | E3: cost of proof-of-work |
| `e4_validation.py` | E4: validation time against chain length |
| `e5_attack.py` | E5: 51% double-spend simulation |
| `results/` | Raw data (CSV) and graphs (PNG) |
| `block.py` | Early exercise, superseded by `chain.py` |
| `requirements.txt` | Python dependencies |

## Lab setup

Our lab is a Kali Linux virtual machine on VirtualBox (4 CPU cores, 6 GB RAM). Any Linux system with Python 3.10 or newer should work; we used Python 3.14.

If `git` or `venv` is missing:

```bash
sudo apt update
sudo apt install git python3-venv
```

Get the code and install the dependencies (this needs internet access):

```bash
git clone https://github.com/AMZeidan229/blockchain-security-project.git
cd blockchain-security-project
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Run `source .venv/bin/activate` again in every new terminal. The experiments themselves need no network.

## Run the demos

```bash
python chain.py
```

Expected output:

```
Clean chain: (True, None, 'ok')
After editing a grade: (False, 1, 'transactions do not match Merkle root')
Altered after signing: Rejected: invalid signature
Signature valid but signer not allowed: False
```

```bash
python nodes.py
```

Expected output:

```
Observer before attack: ['Student 1: F', 'Student 2: B']
Secret chain adopted: True
Observer after attack: ['Student 2: B']
```

## Run the experiments

Each script prints a table and writes to `results/`, **overwriting the files there**. Copy the folder first if you want to keep our data.

| Command | What it does | Expected result |
|---|---|---|
| `python e1_tamper.py` | 4 attacks, 100 trials each, both ledgers | Naive detects 0%; blockchain detects 100% and names the right block |
| `python e2_forgery.py` | 3 bad entry types, 100 trials each | Naive accepts 100%; blockchain accepts 0% |
| `python e3_mining.py` | Difficulties 1 to 5 (100 runs; 50 at difficulty 5) | Mean attempts close to 16^d |
| `python e4_validation.py` | Chains of 10, 50, 100, 500 blocks, difficulty 3 | Validation time grows linearly, far below mining time |
| `python e5_attack.py` | Shares 10–60%, 1–6 confirmations, 10,000 trials each | Success rises with share and falls with confirmations below 50% |

E3 takes a few minutes. Mining is random and timings depend on the machine, so E3 and E4 numbers change between runs. E3 has a shorter option: `python e3_mining.py --runs 30 --runs5 10`.

## How the design works

1. **Transaction:** `{sender, data, timestamp, signature}`. The Ed25519 signature covers the other three fields.
2. **Authorization:** the sender's public key must be in `ALLOWED_SIGNERS`.
3. **Merkle root:** transaction hashes are paired until one remains; an odd hash is duplicated.
4. **Block:** the SHA-256 hash covers index, timestamp, Merkle root, previous hash and nonce.
5. **Proof-of-work:** the hash must start with `DIFFICULTY` hex zeros.
6. **Validation:** checks the Merkle root, stored hash, proof-of-work, previous-hash link, and every signature and signer.

## Known limits

- A stolen instructor key defeats the design. Keys are created at runtime, with no secure storage or revocation.
- A large enough mining share can rewrite history (see E5).
- **Duplicate-transaction flaw:** in a block with three transactions, appending a copy of the third leaves the Merkle root unchanged, so validation still passes (compare CVE-2012-2459). Not fixed.
- Deleting the last blocks is not detected by validating that copy alone.
- A signed entry can be replayed, because there is no sequence number.
- Grades are stored in plain text; there is no authentication or access control.
- Nodes are simulated inside one program, with no real networking.

## References

See the project report for the full list and the AI-use statement. License: see `LICENSE`.
