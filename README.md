# Minimum Spanning Tree Blitz — Fastest Solver Wins

Entry for the [make.fun](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
competition **Minimum Spanning Tree Blitz: Fastest Solver Wins** (total reward $2.00, entry fee $0.00).

## What it does

`main.py` (Python 3, standard library only) reads one graph from stdin and
prints one integer: the exact total weight of its minimum spanning tree,
or `-1` if the graph is not connected.

Input format:

```
V E
u v w
u v w
...
```

`V` vertices (0-based), `E` edges, integer weights (negative weights allowed,
self-loops ignored, duplicate edges allowed). Single vertex prints `0`.

## How it is fast

* **Parsing:** one C-speed pass — `map(int, sys.stdin.buffer.read().split())`,
  then slicing recovers the three columns with no Python loop.
* **Early exits:** fewer than `V-1` edges, or any vertex that never appears
  in an edge (isolated vertex), immediately prints `-1` without sorting.
* **Adaptive algorithm:** Kruskal with C-sorted packed tuples + inline
  path-halving union-find (union by size) for sparse graphs; lazy heap Prim
  for very dense graphs (`E > 25V`), where sorting every edge costs more
  than Prim's heap work. Both branches exit as soon as the MST is complete.
* **Constants:** `gc` disabled (no cyclic garbage is created), local
  bindings everywhere, no per-edge function calls in the hot loop.

## Local validation

* Correctness: **337/337 cases pass** against an independent O(V²) Prim
  reference — random small graphs, medium dense graphs, and edge cases
  (disconnected, 1 vertex, equal weights, negative weights, self-loops,
  duplicate edges, huge weights, isolated vertex).
* Benchmarks (this machine, best of 3, incl. interpreter startup):
  * Sparse V=100k E=300k: **0.81s** vs 0.98s naive Kruskal (**1.22×**)
  * Sparse V=50k E=150k: **0.40s** vs 0.62s naive Kruskal (**1.55×**)
  * Dense V=3000 E=1M: **2.26s** vs 2.51s naive Kruskal (**1.11×**)
  * Dense V=5000 E=1M: **2.23s** vs 2.73s naive Kruskal (**1.23×**)
  * Disconnected V=100k E=300k: **0.27s** vs 0.92s naive Kruskal (**3.42×**)

## Run

```sh
python3 main.py < graph.txt
```

## License

MIT — see `LICENSE`.
