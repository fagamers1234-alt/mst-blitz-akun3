#!/usr/bin/env python3
"""Minimum Spanning Tree Blitz: Fastest Solver Wins (make.fun).

Reads one graph from stdin: first line "V E", then E lines "u v w"
(0-based endpoints, integer weight, possibly negative). Prints the exact
total weight of the minimum spanning tree, or -1 if the graph is not
connected. Single vertex -> 0.

Strategy (Python 3 stdlib only, tuned for CPU time vs a do-nothing control):
  * Parse with one C-speed pass: map(int, stdin.buffer.read().split()).
  * Slicing (also C-speed) recovers the three columns without a Python loop.
  * Cheap early exits: too few edges, or a vertex that never appears in any
    edge (isolated -> disconnected).
  * Adaptive algorithm: Kruskal with packed-tuple sort + inline path-halving
    union-find for sparse graphs; lazy heap Prim for very dense graphs,
    where sorting every edge costs more than Prim's heap work.
  * gc disabled: no cyclic garbage is created, so collection is pure cost.
"""

import gc
import heapq
import sys


def _kruskal(n, us, vs, ws):
    """Kruskal; edges built and sorted with C-speed zip/sort, union-find
    with inline path halving and union by size. Early exit at n-1 edges."""
    edges = list(zip(ws, us, vs))
    edges.sort()
    parent = list(range(n))
    size = [1] * n
    total = 0
    taken = 0
    need = n - 1
    for w, u, v in edges:
        while parent[u] != u:
            parent[u] = parent[parent[u]]
            u = parent[u]
        ru = u
        while parent[v] != v:
            parent[v] = parent[parent[v]]
            v = parent[v]
        if ru != v:
            if size[ru] < size[v]:
                ru, v = v, ru
            parent[v] = ru
            size[ru] += size[v]
            total += w
            taken += 1
            if taken == need:
                break
    return total if taken == need else -1


def _prim(n, us, vs, ws):
    """Lazy heap Prim; adjacency built once, best[] tracks the cheapest
    crossing edge per vertex. Early exit at n vertices taken."""
    adj = [[] for _ in range(n)]
    for u, v, w in zip(us, vs, ws):
        if u != v:
            adj[u].append((v, w))
            adj[v].append((u, w))
    in_tree = bytearray(n)
    best = [None] * n
    best[0] = 0
    heap = [(0, 0)]
    heappush = heapq.heappush
    heappop = heapq.heappop
    total = 0
    taken = 0
    while heap:
        w, u = heappop(heap)
        if in_tree[u] or w != best[u]:
            continue
        in_tree[u] = 1
        total += w
        taken += 1
        if taken == n:
            break
        for v, w2 in adj[u]:
            if not in_tree[v]:
                bv = best[v]
                if bv is None or w2 < bv:
                    best[v] = w2
                    heappush(heap, (w2, v))
    return total if taken == n else -1


def solve() -> None:
    gc.disable()
    data = list(map(int, sys.stdin.buffer.read().split()))
    if not data:
        return
    n = data[0]
    if n <= 1:
        sys.stdout.write("0")
        return
    m = data[1] if len(data) > 1 else 0
    if m < n - 1:
        sys.stdout.write("-1")
        return
    us = data[2::3]
    vs = data[3::3]
    # A vertex that never occurs in any edge is isolated -> disconnected.
    # Set construction is a C-speed loop; this skips the sort entirely
    # on disconnected inputs.
    seen = set(us)
    seen.update(vs)
    if len(seen) < n:
        sys.stdout.write("-1")
        return
    ws = data[4::3]
    # Dense graphs: Prim's heap work beats sorting every edge.
    if m > 25 * n:
        total = _prim(n, us, vs, ws)
    else:
        total = _kruskal(n, us, vs, ws)
    sys.stdout.write(str(total))


if __name__ == "__main__":
    solve()
