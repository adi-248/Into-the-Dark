# Book 2, Chapter 2: PGP in practice

**Goal:** learn to verify a download. This is the single most useful PGP skill for a security learner.

## Part 1: practise on your own key
```bash
gpg --full-generate-key                 # use a made-up name and email
gpg --armor --export "Your Test Name" > mypublic.asc
echo "hello lab" > note.txt
gpg --clearsign note.txt                # creates note.txt.asc
gpg --verify note.txt.asc               # Good signature
# now edit one word inside note.txt.asc and verify again: it must fail
```
Never reuse this test key for anything real.

## Part 2: verify a real download
1. Download the file **and** its `.asc` from the project's official site (for example torproject.org).
2. Import the signing key as described on the project's support page.
3. Compare the key's **fingerprint** with the one on the official site (use a second source if you can).
4. Run:
   ```bash
   chmod +x verify_download.sh
   ./verify_download.sh <file> <file>.asc
   ```
5. Treat `BAD SIGNATURE` as a failed check: delete the file and download again.

## Questions
- Why is a signature stronger than a checksum?
- What does "not certified with a trusted signature" mean, and why is it normal?
- What could an attacker do if they controlled both the download and the checksum on a website?
