"""Command line interface: init, record, verify, summary."""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

from .core import ledger_path, markdown_summary, read_receipts, record, verify


def _parse_test(spec: str) -> dict:
    if "=" not in spec:
        raise argparse.ArgumentTypeError("test must look like 'command=exit_code'")
    command, _, code = spec.rpartition("=")
    return {"command": command, "exit_code": int(code)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="agent-receipts",
                                     description="Proof ledger for coding-agent work")
    parser.add_argument("--root", default=".", help="repository root (default: .)")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("init", help="create the ledger directory")

    rec = sub.add_parser("record", help="append a receipt")
    rec.add_argument("--title", required=True)
    rec.add_argument("--summary", default="")
    rec.add_argument("--test", action="append", type=_parse_test, default=[],
                     help="'command=exit_code', repeatable")
    rec.add_argument("--run-test", default="",
                     help="run this command now and record its real exit code")
    rec.add_argument("--url", action="append", default=[], help="verified URL, repeatable")
    rec.add_argument("--claim", action="append", default=[])
    rec.add_argument("--unverified", action="append", default=[])
    rec.add_argument("--approver", default="")
    rec.add_argument("--actor", default="agent")

    sub.add_parser("verify", help="verify the hash chain")
    sub.add_parser("summary", help="print Markdown summary of the latest receipt")
    sub.add_parser("list", help="list receipts")

    args = parser.parse_args(argv)
    root = Path(args.root).resolve()

    if args.command == "init":
        path = ledger_path(root)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.touch(exist_ok=True)
        print(f"Ledger ready at {path}")
        return 0

    if args.command == "record":
        tests = list(args.test)
        if args.run_test:
            proc = subprocess.run(args.run_test, shell=True, cwd=root)
            tests.append({"command": args.run_test, "exit_code": proc.returncode})
        receipt = record(root, title=args.title, summary=args.summary, tests=tests,
                         urls=args.url, claims=args.claim,
                         unverified=args.unverified, approver=args.approver,
                         actor=args.actor)
        print(json.dumps(receipt, indent=2))
        return 0

    if args.command == "verify":
        ok, problems = verify(root)
        if ok:
            print(f"OK: {len(read_receipts(root))} receipt(s), chain intact")
            return 0
        for problem in problems:
            print(f"FAIL: {problem}", file=sys.stderr)
        return 1

    if args.command == "summary":
        receipts = read_receipts(root)
        if not receipts:
            print("No receipts yet.", file=sys.stderr)
            return 1
        print(markdown_summary(receipts[-1]), end="")
        return 0

    if args.command == "list":
        for r in read_receipts(root):
            print(f"#{r['index']} {r['timestamp']} {r['title']} [{r['hash'][:12]}]")
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
