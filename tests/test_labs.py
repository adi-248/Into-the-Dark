import base64
import hashlib
import importlib.util
import os
import socket
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(rel):
    path = os.path.join(ROOT, rel)
    spec = importlib.util.spec_from_file_location(os.path.basename(rel)[:-3], path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


port_checker = load("book1/ch02-scripting/port_checker.py")
ssh = load("book1/ch02-scripting/ssh_fail_counter.py")
file_hash = load("book1/ch02-scripting/file_hash.py")
trace = load("book2/ch01-tracing/trace_lab.py")
onion = load("book2/ch07-onion-verify/compare_addresses.py")


def make_v3(seed=b"x"):
    """Build a structurally valid v3 address from fake key bytes (not a real service)."""
    pub = hashlib.sha256(seed).digest()
    ver = b"\x03"
    chk = hashlib.sha3_256(b".onion checksum" + pub + ver).digest()[:2]
    return base64.b32encode(pub + chk + ver).decode().lower()


class PortChecker(unittest.TestCase):
    def test_parse_ports(self):
        self.assertEqual(port_checker.parse_ports(["80", "20-22", "80"]), [20, 21, 22, 80])
        with self.assertRaises(ValueError):
            port_checker.parse_ports(["70000"])

    def test_refuses_public_without_flag(self):
        self.assertEqual(port_checker.main(["8.8.8.8", "53"]), 3)

    def test_detects_open_local_port(self):
        s = socket.socket()
        s.bind(("127.0.0.1", 0))
        s.listen(1)
        port = s.getsockname()[1]
        try:
            self.assertTrue(port_checker.check_port("127.0.0.1", port))
        finally:
            s.close()
        self.assertFalse(port_checker.check_port("127.0.0.1", port, timeout=0.3))


class SshCounter(unittest.TestCase):
    def test_counts(self):
        lines = [
            "sshd[1]: Failed password for root from 203.0.113.5 port 22 ssh2",
            "sshd[2]: Failed password for invalid user bob from 203.0.113.5 port 23 ssh2",
            "sshd[3]: Accepted publickey for alice from 192.0.2.1 port 24 ssh2",
            "sshd[4]: Failed password for root from 198.51.100.9 port 25 ssh2",
        ]
        by_ip, by_user = ssh.count_failures(lines)
        self.assertEqual(by_ip["203.0.113.5"], 2)
        self.assertEqual(by_ip["198.51.100.9"], 1)
        self.assertEqual(by_user["root"], 2)
        self.assertEqual(by_user["bob"], 1)

    def test_sample_log_total(self):
        with open(os.path.join(ROOT, "book1/ch02-scripting/sample_auth.log")) as f:
            by_ip, _ = ssh.count_failures(f)
        self.assertEqual(sum(by_ip.values()), 60)


class FileHash(unittest.TestCase):
    def test_known_digest(self):
        with tempfile.NamedTemporaryFile(delete=False) as t:
            t.write(b"abc")
        try:
            self.assertEqual(
                file_hash.sha256_file(t.name),
                "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
            )
        finally:
            os.unlink(t.name)


class Tracing(unittest.TestCase):
    def setUp(self):
        self.data = trace.load(os.path.join(ROOT, "book2/ch01-tracing/synthetic_chain.json"))
        self.txs = self.data["transactions"]

    def test_clusters(self):
        clusters = trace.cluster_by_common_input(self.txs)
        self.assertIn(["addr_buyer_A", "addr_buyer_B"], clusters)
        self.assertIn(["addr_MARKET_hot", "addr_MARKET_hot2"], clusters)

    def test_change_guesses(self):
        g = trace.guess_change(self.txs)
        self.assertEqual(g["tx1"], "addr_buyer_change1")
        self.assertEqual(g["tx3"], "addr_vendor_change")

    def test_follow_reaches_exchange(self):
        routes = trace.follow(self.txs, "addr_vendor_1", self.data["labels"])
        entities = [e for _, e in routes]
        self.assertTrue(any("ExampleExchange" in e for e in entities))


class OnionVerify(unittest.TestCase):
    def test_valid_address(self):
        ok, _ = onion.validate(make_v3() + ".onion")
        self.assertTrue(ok)

    def test_url_form_is_normalised(self):
        a = make_v3()
        self.assertEqual(onion.normalise(f"HTTP://{a.upper()}.onion/path"), a)

    def test_one_character_change_breaks_checksum_or_differs(self):
        a = make_v3()
        b = ("b" if a[10] != "b" else "c").join([a[:10], a[11:]])
        self.assertEqual(onion.diff_positions(a, b), [10])
        ok, _ = onion.validate(b)
        self.assertFalse(ok)

    def test_v2_and_garbage_rejected(self):
        self.assertFalse(onion.validate("abcdefghijklmnop.onion")[0])
        self.assertFalse(onion.validate("not-an-address")[0])

    def test_check_csv(self):
        a = make_v3(b"y")
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as t:
            t.write("name,full_address,source,rung,date_checked\n")
            t.write(f"Test Org,{a}.onion,https://example.org,1,2026-12-20\n")
        try:
            self.assertEqual(onion.main(["check-csv", t.name, a]), 0)
            other = make_v3(b"z")
            self.assertEqual(onion.main(["check-csv", t.name, other]), 1)
        finally:
            os.unlink(t.name)


if __name__ == "__main__":
    unittest.main()
