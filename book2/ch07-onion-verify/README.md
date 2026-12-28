# Book 2, Chapter 7: verify an onion address

**Goal:** practise the source ladder and the whole-address comparison habit. Nothing here connects to Tor or to any site.

## Steps

1. Choose three organisations that publish official onion addresses (the book suggests the Tor Project, DuckDuckGo and the BBC).
2. Find each address on the organisation's **own HTTPS website** (rung 1 of the ladder). Copy and paste it; never retype.
3. Copy `verified_sources_template.csv` to `my-verified-sources.csv` and fill in one row per site: name, full address, source page, rung, date checked.
4. Validate each address:
   ```bash
   python3 compare_addresses.py validate <address>
   ```
   This checks format and the built-in checksum. A valid format does **not** prove a site is genuine; it only catches typos and mangled addresses.
5. Ask a friend to change one character in each address. Compare by eye first, then with the tool:
   ```bash
   python3 compare_addresses.py compare <verified> <altered>
   python3 compare_addresses.py check-csv my-verified-sources.csv <altered>
   ```
6. Count how many changes you caught by eye versus with the tool.
7. Only then, in your isolated lab and using the first-visit routine in Chapter 7.6, open the real addresses.

## Questions

- Why does a correct checksum not prove an address belongs to the organisation you think it does?
- Why is a "near-match" more dangerous than a completely different address?
- Which rung of the ladder would you be on if the address came from a search result?
