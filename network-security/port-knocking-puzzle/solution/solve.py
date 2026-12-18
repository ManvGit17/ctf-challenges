#!/usr/bin/env python3
"""Reference solver for The Port-Knocking Puzzle.

Usage: python solve.py [base_url]
"""
import sys
import requests

# The log names the sequence as nodes B, C, D, E. Node C's "re-bind" to 8022
# is explicitly reported as failed in the very next log line, so it reverts
# to its original port, 8021. A script that trusts the last bind it sees
# (8022) gets banned instantly.
KNOCK_SEQUENCE = [8033, 8021, 8045, 8011]


def solve(base_url="http://localhost:8000"):
    base_url = base_url.rstrip("/")
    session = requests.Session()

    print(f"[*] Knocking {KNOCK_SEQUENCE} as fast as possible (window is 1 second)...")
    for port in KNOCK_SEQUENCE:
        resp = session.post(f"{base_url}/api/knock", json={"port": port}, timeout=5)
        print(f"    {port} -> {resp.status_code} {resp.json()}")
        if resp.status_code != 200:
            print("[-] Knock rejected, sequence failed.")
            sys.exit(1)

    resp = session.get(f"{base_url}/api/admin", timeout=5)
    data = resp.json()
    if "flag" not in data:
        print(f"[-] No flag: {data}")
        sys.exit(1)

    print(f"[+] Flag: {data['flag']}")
    return data["flag"]


if __name__ == "__main__":
    url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"
    solve(url)
