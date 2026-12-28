#!/usr/bin/env python3
"""Print the SHA-256 hash of a file, optionally checking it against an expected value.

Book 1, Chapter 2 lab. Usage:
    python3 file_hash.py some.iso
    python3 file_hash.py some.iso --expect 9f86d081...

Remember (Book 2, Chapter 2): a matching checksum proves the file matches a
number. It does not prove who published that number. Prefer a PGP signature.
"""
import argparse
import hashlib
import hmac
import sys


def sha256_file(path, chunk=1024 * 1024):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while block := f.read(chunk):
            h.update(block)
    return h.hexdigest()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("path")
    ap.add_argument("--expect", help="expected SHA-256 hex digest")
    args = ap.parse_args(argv)
    try:
        digest = sha256_file(args.path)
    except OSError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    print(f"{digest}  {args.path}")
    if args.expect:
        if hmac.compare_digest(digest, args.expect.strip().lower()):
            print("MATCH")
            return 0
        print("MISMATCH: do not use this file", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
