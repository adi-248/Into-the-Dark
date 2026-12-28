#!/usr/bin/env python3
"""Count failed SSH logins per source IP in an auth.log file.

Book 1, Chapter 2 lab. Usage:
    python3 ssh_fail_counter.py sample_auth.log
    python3 ssh_fail_counter.py /var/log/auth.log --top 5 --min 3
"""
import argparse
import re
import sys
from collections import Counter

# Matches both "Failed password for root from 1.2.3.4 port 22 ssh2"
# and "Failed password for invalid user bob from 1.2.3.4 port 22 ssh2".
FAILED = re.compile(
    r"Failed (?:password|publickey) for (?:invalid user )?(?P<user>\S+) "
    r"from (?P<ip>[0-9a-fA-F:.]+) port \d+"
)


def count_failures(lines):
    by_ip, by_user = Counter(), Counter()
    for line in lines:
        m = FAILED.search(line)
        if m:
            by_ip[m.group("ip")] += 1
            by_user[m.group("user")] += 1
    return by_ip, by_user


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("logfile")
    ap.add_argument("--top", type=int, default=10)
    ap.add_argument("--min", type=int, default=1, help="only show IPs with at least this many failures")
    args = ap.parse_args(argv)
    try:
        with open(args.logfile, encoding="utf-8", errors="replace") as f:
            by_ip, by_user = count_failures(f)
    except OSError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    print("Failed logins by source IP")
    for ip, n in [x for x in by_ip.most_common(args.top) if x[1] >= args.min]:
        print(f"  {n:>5}  {ip}")
    print("\nMost-tried usernames")
    for user, n in by_user.most_common(args.top):
        print(f"  {n:>5}  {user}")
    print(f"\nTotal failures: {sum(by_ip.values())} from {len(by_ip)} IPs")
    return 0


if __name__ == "__main__":
    sys.exit(main())
