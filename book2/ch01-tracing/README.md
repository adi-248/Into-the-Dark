# Book 2, Chapter 1: trace a synthetic blockchain

**Goal:** see how clustering and change detection work, and why the exchange is the weak point. All data is invented; no real network is touched and no crypto is sent or bought.

```bash
python3 trace_lab.py synthetic_chain.json addr_vendor_1
python3 trace_lab.py synthetic_chain.json addr_buyer_A
```

## What the script does
1. **Common-input ownership:** groups addresses spent together in one transaction.
2. **Change detection (simplified):** guesses which output returns to the sender.
3. **Following the flow:** walks forward from an address, through every output, until it reaches an address labelled as an exchange or market.

## Your tasks
1. Open `synthetic_chain.json` and draw the five transactions on paper.
2. Which two clusters does rule 1 find? Which labelled entity does `addr_vendor_1` reach, and through which mule address?
3. Rule 2 makes guesses. Can you find a transaction where it would guess wrong? Add one to the JSON and test it.
4. Where in this chain would an analyst send a legal request, and what would the exchange hold that the blockchain does not?
5. Add a CoinJoin-style transaction (many equal outputs). What happens to rule 1 and rule 2?

Real tracing uses far more signals and much larger data. This is a teaching toy.
