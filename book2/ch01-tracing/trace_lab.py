#!/usr/bin/env python3
"""Cluster and trace a SYNTHETIC blockchain (Book 2, Chapter 1 lab).

All addresses and transactions in synthetic_chain.json are invented. Nothing
here touches a real network. The lab shows two analyst rules:

  1. Common-input ownership: addresses spent together probably share an owner.
  2. Change detection (simplified): when a payment has one round-number output
     (a multiple of 0.5) and one non-round output to an address not seen before,
     the non-round one is probably change returning to the sender. Real
     analysts combine many such signals; any single one can be wrong.

Then it follows the flow forward from a start address until it reaches an
address labelled as a regulated exchange, which is where an analyst would
send a legal request.

    python3 trace_lab.py synthetic_chain.json START_ADDRESS
"""
import json
import sys
from collections import defaultdict


class UnionFind:
    def __init__(self):
        self.parent = {}

    def find(self, x):
        self.parent.setdefault(x, x)
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.parent[rb] = ra


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def cluster_by_common_input(txs):
    uf = UnionFind()
    for tx in txs:
        ins = [i["address"] for i in tx["inputs"]]
        for a in ins:
            uf.find(a)
        for a in ins[1:]:
            uf.union(ins[0], a)
    groups = defaultdict(set)
    for a in list(uf.parent):
        groups[uf.find(a)].add(a)
    return [sorted(g) for g in groups.values() if len(g) > 1]


def is_round(amount):
    return round(amount * 2, 8) == round(amount * 2)  # 0.5, 1.0, 2.5, ...


def guess_change(txs):
    """Return {txid: change_address} using the simplified rule above."""
    seen = set()
    guesses = {}
    for tx in sorted(txs, key=lambda t: t["time"]):
        outs = tx["outputs"]
        if len(outs) == 2:
            round_outs = [o for o in outs if is_round(o["amount"])]
            odd_outs = [o for o in outs if not is_round(o["amount"])]
            if len(round_outs) == 1 and len(odd_outs) == 1 and odd_outs[0]["address"] not in seen:
                guesses[tx["txid"]] = odd_outs[0]["address"]
        for o in outs:
            seen.add(o["address"])
        for i in tx["inputs"]:
            seen.add(i["address"])
    return guesses


def follow(txs, start, labels, max_hops=10):
    """Follow coins forward from `start`, breadth-first, through every output.

    Returns a list of (path, entity) for each route that reaches an address
    with a label, where path is a list of (txid, from_address, to_address, amount).
    """
    by_input = defaultdict(list)
    for tx in txs:
        for i in tx["inputs"]:
            by_input[i["address"]].append(tx)
    found, queue, seen = [], [(start, [])], {start}
    while queue:
        addr, path = queue.pop(0)
        if len(path) >= max_hops:
            continue
        for tx in sorted(by_input.get(addr, []), key=lambda t: t["time"]):
            for out in tx["outputs"]:
                step = path + [(tx["txid"], addr, out["address"], out["amount"])]
                if out["address"] in labels:
                    found.append((step, labels[out["address"]]))
                elif out["address"] not in seen:
                    seen.add(out["address"])
                    queue.append((out["address"], step))
    return found


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    if len(argv) != 2:
        print(__doc__)
        return 2
    data = load(argv[0])
    txs, labels = data["transactions"], data["labels"]

    print("== Rule 1: common-input clusters ==")
    for i, c in enumerate(cluster_by_common_input(txs), 1):
        print(f"  Cluster {i}: {', '.join(c)}")

    print("\n== Rule 2: likely change outputs ==")
    for txid, addr in guess_change(txs).items():
        print(f"  {txid}: {addr}")

    print(f"\n== Following the money from {argv[1]} ==")
    routes = follow(txs, argv[1], labels)
    if not routes:
        print("  No labelled entity reached. The trail goes cold (or needs more data).")
    for path, entity in routes:
        print(f"  Reached: {entity}")
        for txid, a, b, amt in path:
            print(f"    {txid}: {a} -> {b}  ({amt} coins)")
    print("\nAn analyst would now send a legal request to each regulated exchange reached.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
