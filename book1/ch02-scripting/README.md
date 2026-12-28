# Book 1, Chapter 2: three scripts

**Goal:** write and understand the three scripts the chapter asks for. Try writing your own first, then compare with these.

| Script | What it does |
|---|---|
| `port_checker.py` | Checks TCP ports on a host you own. Refuses public addresses unless you pass `--i-have-permission`. |
| `ssh_fail_counter.py` | Counts failed SSH logins per IP and per username. |
| `file_hash.py` | Prints a file's SHA-256 and can check it against an expected value. |

```bash
python3 ssh_fail_counter.py sample_auth.log --top 3
python3 file_hash.py sample_auth.log
python3 port_checker.py 127.0.0.1 22 80 443
```

`sample_auth.log` is synthetic. All IP addresses come from ranges reserved for documentation (RFC 5737).

**Questions**
1. Which IP would you block first, and why might blocking by IP alone not be enough?
2. What would the script miss if an attacker tried one password per IP?
3. Extend `ssh_fail_counter.py` to flag any IP with 10 or more failures in five minutes.
4. Why does `file_hash.py` use `hmac.compare_digest` rather than `==`?
