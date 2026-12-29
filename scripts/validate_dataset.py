#!/usr/bin/env python3
"""Backwards-compatible read-only validation wrapper delegating to build_atlas.py --check."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys


def main() -> int:
    parser = argparse.ArgumentParser(description="Read-only validator delegating to scripts/build_atlas.py --check.")
    parser.add_argument("--verify-determinism", action="store_true", help="Kept for compatibility; always checked.")
    parser.add_argument("--print-summary", action="store_true", help="Print table row counts and SHA-256 prefixes.")
    args = parser.parse_args()

    cmd = [sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "build_atlas.py"), "--check"]
    if args.print_summary:
        cmd.append("--print-summary")
    return subprocess.run(cmd).returncode


if __name__ == "__main__":
    raise SystemExit(main())
