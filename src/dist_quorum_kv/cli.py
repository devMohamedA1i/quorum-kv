"""CLI for dist-quorum-kv."""

from __future__ import annotations

import argparse
import json

from . import __version__
from .core import QuorumKV


def build_parser():
    p = argparse.ArgumentParser(
        prog="dist-quorum-kv", description="Demo quorum reads/writes with failures and repair."
    )
    p.add_argument("--nodes", default="n1,n2,n3,n4,n5")
    p.add_argument("--n", type=int, default=3)
    p.add_argument("--r", type=int, default=2)
    p.add_argument("--w", type=int, default=2)
    p.add_argument("--down", default="", help="comma-separated nodes to mark down")
    p.add_argument("--sloppy", action="store_true")
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    nodes = [n.strip() for n in args.nodes.split(",") if n.strip()]
    kv = QuorumKV(nodes, n=args.n, r=args.r, w=args.w, sloppy=args.sloppy)
    written = kv.write("user:42", "ada")
    down = [x.strip() for x in args.down.split(",") if x.strip()]
    if down:
        kv.set_down(*down)
    read = kv.read("user:42")
    result = {"write": written, "read": read}
    print(
        json.dumps(result, indent=2)
        if args.json
        else f"write_ok={written['ok']} read_value={read.get('value')}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
