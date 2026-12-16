# mkfn-roads32: fast multi-hub shortest paths in Python

[![bounty](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/aditisstillalive/mkfn-roads32/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/aditisstillalive/mkfn-roads32/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

Entry for the make.fun bounty **32 Road Networks: Fastest Python Shortest Paths**.

For each map in `/input/<id>.in`, `main.py` runs one Dijkstra from all hubs at once over one-way roads. It writes `<reachable nodes> <sum of distances>` per map to `/output/<id>.out`. `MAKEFUN_INPUT_DIR` and `MAKEFUN_OUTPUT_DIR` override the two directories.

Design, tuned for CPU time under `python3 -P -s` on a read-only file system:

- It imports only C builtins (`gc`, `_heapq`, `_json`, `os`), so no `.py` module is compiled on each run.
- The whole file is parsed as one JSON array by `_json`'s C scanner: spaces and newlines become commas. That costs about 15–25% less than `split()` + `map(int, …)`, and it falls back to the latter for input that isn't JSON-clean.
- The cyclic GC is disabled, which saved about 10% of CPU. The road tuples would otherwise set off repeated collections.
- Roads are kept as `(v, w)` tuples in per-node lists. Heap entries are packed integers (`dist << 13 | node`; N ≤ 5000 < 8192), and stale entries are skipped.
- The reachable count and the distance sum come from `list.count` and `sum` at C speed.

These variants were measured and rejected because they were slower: per-node dedupe of parallel roads, globally sorted packed road arrays, roads packed as `w << 13 | v`, the `_csv` parser, `groupby` grouping, and early exit once every node is settled.

Python 3.13, standard library only. MIT licensed.
