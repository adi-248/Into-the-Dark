#!/usr/bin/env python3
"""Check whether TCP ports are open on a host you own.

Book 1, Chapter 2 lab. Usage:
    python3 port_checker.py 127.0.0.1 22 80 443
    python3 port_checker.py 192.168.1.10 1-1024

Safety: by default only loopback and private (RFC 1918) addresses are allowed.
To check a public host you must pass --i-have-permission and own or have
written permission to test it.
"""
import argparse
import ipaddress
import socket
import sys


def parse_ports(items):
    ports = []
    for item in items:
        if "-" in item:
            lo, hi = item.split("-", 1)
            lo, hi = int(lo), int(hi)
            if lo > hi:
                raise ValueError(f"bad range: {item}")
            ports.extend(range(lo, hi + 1))
        else:
            ports.append(int(item))
    for p in ports:
        if not 1 <= p <= 65535:
            raise ValueError(f"port out of range: {p}")
    return sorted(set(ports))


def is_private_target(host):
    """True if every address the host resolves to is loopback or private."""
    infos = socket.getaddrinfo(host, None, proto=socket.IPPROTO_TCP)
    addrs = {ipaddress.ip_address(i[4][0]) for i in infos}
    return all(a.is_loopback or a.is_private for a in addrs)


def check_port(host, port, timeout=1.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("host")
    ap.add_argument("ports", nargs="+", help="ports or ranges, e.g. 22 80 1-1024")
    ap.add_argument("--timeout", type=float, default=1.0)
    ap.add_argument("--i-have-permission", action="store_true",
                    help="required for non-private hosts; only use on systems you own or have written permission to test")
    args = ap.parse_args(argv)

    try:
        ports = parse_ports(args.ports)
        private = is_private_target(args.host)
    except (ValueError, socket.gaierror) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    if not private and not args.i_have_permission:
        print("Refusing: that host is not on a private or loopback address.\n"
              "Only test machines you own or have written permission to test.\n"
              "If that is the case, add --i-have-permission.", file=sys.stderr)
        return 3

    open_ports = [p for p in ports if check_port(args.host, p, args.timeout)]
    for p in ports:
        state = "open" if p in open_ports else "closed/filtered"
        try:
            name = socket.getservbyport(p, "tcp")
        except OSError:
            name = "-"
        if p in open_ports or len(ports) <= 20:
            print(f"{p:>5}/tcp  {state:<16} {name}")
    print(f"\n{len(open_ports)} open of {len(ports)} checked on {args.host}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
