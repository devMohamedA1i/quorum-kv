"""Simulated Dynamo-style N/R/W quorum key-value store."""

from __future__ import annotations

import hashlib


def preference_list(key, nodes):
    return sorted(nodes, key=lambda n: hashlib.sha256(f"{key}:{n}".encode()).hexdigest())


class QuorumKV:
    def __init__(self, nodes, n=3, r=2, w=2, sloppy=False):
        if not (1 <= r <= n and 1 <= w <= n and n <= len(nodes)):
            raise ValueError("require 1 <= R,W <= N <= len(nodes)")
        self.nodes = [str(x) for x in nodes]
        self.n = int(n)
        self.r = int(r)
        self.w = int(w)
        self.sloppy = bool(sloppy)
        self.store = {node: {} for node in self.nodes}
        self.down = set()

    def set_down(self, *nodes):
        for node in nodes:
            self.down.add(str(node))

    def set_up(self, *nodes):
        for node in nodes:
            self.down.discard(str(node))

    def _targets(self, key, count):
        pref = preference_list(key, self.nodes)
        primaries = pref[: self.n]
        targets = [node for node in primaries if node not in self.down]
        if self.sloppy and len(targets) < count:
            for node in pref[self.n :]:
                if node not in self.down and node not in targets:
                    targets.append(node)
                if len(targets) >= count:
                    break
        return targets[:count], primaries

    def write(self, key, value):
        targets, primaries = self._targets(key, self.w)
        if len(targets) < self.w:
            return {
                "ok": False,
                "written": targets,
                "reason": f"only {len(targets)} of {self.w} write nodes available",
            }
        version = 1 + max(
            (self.store[node].get(key, {}).get("version", 0) for node in primaries), default=0
        )
        for node in targets:
            self.store[node][key] = {"value": value, "version": version}
        return {"ok": True, "written": targets, "version": version, "pref": primaries}

    def read(self, key, repair=True):
        targets, primaries = self._targets(key, self.r)
        if len(targets) < self.r:
            return {
                "ok": False,
                "reason": f"only {len(targets)} of {self.r} read nodes available",
                "targets": targets,
            }
        found = [
            (self.store[n][key]["version"], n, self.store[n][key]["value"])
            for n in targets
            if key in self.store[n]
        ]
        if not found:
            return {"ok": True, "value": None, "version": 0, "repaired": [], "targets": targets}
        found.sort(reverse=True)
        version, _node, value = found[0]
        repaired = []
        if repair:
            for node in primaries:
                if node in self.down:
                    continue
                current = self.store[node].get(key)
                if current is None or current["version"] < version:
                    self.store[node][key] = {"value": value, "version": version}
                    repaired.append(node)
        return {
            "ok": True,
            "value": value,
            "version": version,
            "repaired": repaired,
            "targets": targets,
        }

    def node_state(self, node):
        return dict(self.store.get(str(node), {}))
