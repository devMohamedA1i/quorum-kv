# dist-quorum-kv

Simulated Dynamo-style N/R/W quorum key-value store with preference lists, read repair, node failures, and sloppy quorums. Built with Python for distributed systems, queues, and resilience, it is designed to run locally and be exercised entirely offline in tests.

## Problem

Quorum math decides availability: writes need W acknowledgements, reads consult R replicas and repair stale ones. This simulator makes those tradeoffs concrete and testable.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Run a write/read demo:

```bash
dist-quorum-kv --json
```

3. With two nodes down (strict quorum fails):

```bash
dist-quorum-kv --down n1,n2 --json
```

## Architecture

Preference order is deterministic per key (SHA-256 of `key:node`). Versions are per-key counters derived from primaries; reads pick the highest version and write it back to stale primaries. Sloppy mode falls back to non-primary nodes when primaries are down.

## Usage

```python
from dist_quorum_kv import QuorumKV

kv = QuorumKV(["n1", "n2", "n3"], n=3, r=2, w=2)
kv.write("k", "v")
print(kv.read("k")["value"])
```

CLI flags: `--nodes LIST`, `--n`, `--r`, `--w`, `--down LIST`, `--sloppy`, and `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
