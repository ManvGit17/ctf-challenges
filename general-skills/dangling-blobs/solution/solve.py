#!/usr/bin/env python3
"""Usage: python solve.py [repo]   (default ../handout/repo)"""
import pathlib
import re
import subprocess
import sys

repo = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).parent.parent / "handout" / "repo")


def git(*args):
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, check=True).stdout


for line in git("fsck", "--unreachable", "--no-reflogs").splitlines():
    _, kind, sha = line.split()
    if kind != "blob":
        continue
    text = git("cat-file", "-p", sha).strip()
    # the real flag is the one written in leetspeak
    if re.fullmatch(r"flag\{[^}]*\d[^}]*\}", text):
        print(text)
