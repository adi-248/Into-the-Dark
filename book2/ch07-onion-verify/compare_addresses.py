#!/usr/bin/env python3
"""Validate and compare v3 onion addresses (Book 2, Chapter 7 lab).

A v3 onion address is 56 base32 characters followed by ".onion". It encodes
the service's public key (32 bytes), a 2-byte checksum and a version byte (3).
This tool does NOT connect to anything. It only checks text.

    python3 compare_addresses.py validate ADDRESS
    python3 compare_addresses.py compare VERIFIED_ADDRESS CANDIDATE_ADDRESS
    python3 compare_addresses.py check-csv verified_sources.csv CANDIDATE_ADDRESS

Use it to compare the whole address you hold in your verified record with the
one in front of you, instead of eyeballing the first and last few characters.
"""
import argparse
import base64
import csv
import hashlib
import re
import sys

V3_RE = re.compile(r"^[a-z2-7]{56}$")


def normalise(addr):
    a = addr.strip().lower()
    if a.startswith(("http://", "https://")):
        a = a.split("://", 1)[1]
    a = a.split("/", 1)[0]
    if a.endswith(".onion"):
        a = a[: -len(".onion")]
    return a


def validate(addr):
    """Return (ok, reason) for a v3 onion address."""
    a = normalise(addr)
    if len(a) == 16:
        return False, "16 characters: a retired v2 address (switched off in 2021), stale or fake"
    if not V3_RE.match(a):
        return False, f"not a v3 address: expected 56 characters from a-z and 2-7, got {len(a)}"
    raw = base64.b32decode(a.upper())          # 35 bytes
    pubkey, checksum, version = raw[:32], raw[32:34], raw[34:]
    if version != b"\x03":
        return False, "version byte is not 3"
    expected = hashlib.sha3_256(b".onion checksum" + pubkey + version).digest()[:2]
    if expected != checksum:
        return False, "checksum does not match: the address was mistyped or altered"
    return True, "well-formed v3 address (this does NOT prove the site is genuine)"


def diff_positions(a, b):
    a, b = normalise(a), normalise(b)
    n = max(len(a), len(b))
    return [i for i in range(n) if (a[i] if i < len(a) else None) != (b[i] if i < len(b) else None)]


def render_diff(a, b):
    a, b = normalise(a), normalise(b)
    pos = set(diff_positions(a, b))
    marks = "".join("^" if i in pos else " " for i in range(max(len(a), len(b))))
    return f"verified : {a}\ncandidate: {b}\n           {marks}"


def cmd_validate(args):
    ok, why = validate(args.address)
    print(("VALID FORMAT: " if ok else "INVALID: ") + why)
    return 0 if ok else 1


def cmd_compare(args):
    pos = diff_positions(args.verified, args.candidate)
    print(render_diff(args.verified, args.candidate))
    if not pos:
        print("\nIDENTICAL: every character matches your verified record.")
        return 0
    print(f"\nDIFFERENT in {len(pos)} position(s): {', '.join(str(p + 1) for p in pos)}")
    print("Do not visit. Re-check the source on the source ladder (Chapter 7).")
    return 1


def cmd_check_csv(args):
    cand = normalise(args.candidate)
    best = None
    with open(args.csv, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            known = normalise(row["full_address"])
            d = len(diff_positions(known, cand))
            if best is None or d < best[0]:
                best = (d, row)
    if best is None:
        print("The record file is empty.")
        return 2
    d, row = best
    if d == 0:
        print(f"MATCH: {row['name']} (source: {row['source']}, rung {row['rung']}, checked {row['date_checked']})")
        return 0
    print(f"NO EXACT MATCH. Closest record: {row['name']} differs in {d} position(s).")
    if d <= 12:
        print("That is a near-match. This is exactly what a fake mirror looks like. Do not visit.")
    return 1


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("validate"); p.add_argument("address"); p.set_defaults(fn=cmd_validate)
    p = sub.add_parser("compare"); p.add_argument("verified"); p.add_argument("candidate"); p.set_defaults(fn=cmd_compare)
    p = sub.add_parser("check-csv"); p.add_argument("csv"); p.add_argument("candidate"); p.set_defaults(fn=cmd_check_csv)
    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
