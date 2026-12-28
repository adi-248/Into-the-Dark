#!/usr/bin/env bash
# Verify a downloaded file against its detached PGP signature (Book 2, Chapter 2).
#
#   ./verify_download.sh tor-browser-linux-x86_64.tar.xz tor-browser-linux-x86_64.tar.xz.asc
#
# This only wraps `gpg --verify` and explains the result. It does NOT decide
# whether the signing key is genuine: you must compare the key fingerprint
# with the one on the project's official website (step 3 in the book).
set -euo pipefail

if [ "$#" -ne 2 ]; then
  echo "usage: $0 FILE SIGNATURE.asc" >&2
  exit 2
fi
file="$1"; sig="$2"

command -v gpg >/dev/null || { echo "gpg is not installed (apt install gnupg / Gpg4win)" >&2; exit 2; }
[ -f "$file" ] || { echo "no such file: $file" >&2; exit 2; }
[ -f "$sig" ]  || { echo "no such signature: $sig" >&2; exit 2; }

out="$(gpg --status-fd 1 --verify "$sig" "$file" 2>&1 || true)"

if echo "$out" | grep -q "BADSIG"; then
  echo "BAD SIGNATURE. Delete the file and download it again from the official site." >&2
  exit 1
elif echo "$out" | grep -q "NO_PUBKEY"; then
  echo "Signing key not in your keyring. Import it as described on the project's official site, then run again." >&2
  exit 1
elif echo "$out" | grep -q "GOODSIG"; then
  fpr="$(echo "$out" | awk '/VALIDSIG/ {print $3}')"
  echo "Good signature."
  echo "Signing key fingerprint: ${fpr:-unknown}"
  echo
  echo "Now compare that fingerprint with the one published on the official website."
  echo "A 'not certified with a trusted signature' warning is normal; the fingerprint check is what matters."
  exit 0
else
  echo "Could not verify. gpg said:" >&2
  echo "$out" >&2
  exit 1
fi
