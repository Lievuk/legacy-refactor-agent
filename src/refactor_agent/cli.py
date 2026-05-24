"""CLI entrypoint — `refactor-agent scan PATH` and `refactor-agent review`."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .scanner import scan_python


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="refactor-agent")
    sub = p.add_subparsers(dest="cmd", required=True)
    scan = sub.add_parser("scan")
    scan.add_argument("path", type=Path)
    args = p.parse_args(argv)
    if args.cmd == "scan":
        cands = scan_python(args.path)
        for c in cands:
            print(f"{c.path}:{c.line} [{c.pattern}] {c.snippet}")
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
