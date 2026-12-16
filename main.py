"""Multi-hub Dijkstra over up to 32 one-way road maps (stdlib only).

Reads $MAKEFUN_INPUT_DIR/<id>.in (default /input), writes one line per map
"<reachable count> <sum of distances>" to $MAKEFUN_OUTPUT_DIR/<id>.out
(default /output).

CPU budget notes (the grader recompiles every imported .py module on each
run, so only C builtins are imported):
  * parsing: the whole file becomes one JSON array (spaces and LFs -> commas)
    read by _json's C scanner, ~25% cheaper than split() + map(int) because
    no bytes object is made per number;
  * the cyclic GC is off: the many small tuples would otherwise trigger
    repeated full scans of the growing road lists, and nothing here forms
    reference cycles;
  * roads are (v, w) tuples in one list per node; heap entries are packed
    ints dist << 13 | node (N <= 5000 < 8192); outdated entries are skipped;
  * the reachable count and distance sum use list.count and sum (C loops).
"""
import gc
from _heapq import heappush, heappop
from _json import make_scanner
from os import environ, listdir

INF = 1 << 62                       # "unreached"; beyond any real distance


class _JsonCtx:
    """Just the attributes _json.make_scanner reads; ints parse natively."""
    strict = True
    object_hook = object_pairs_hook = parse_constant = None
    parse_float = float
    parse_int = int
    memo = {}


def read_numbers(raw):
    text = raw.rstrip().replace(b" ", b",").replace(b"\n", b",").decode()
    try:
        return make_scanner(_JsonCtx)("[" + text + "]", 0)[0]
    except (ValueError, StopIteration):    # not JSON-clean (e.g. "007", CR)
        return list(map(int, raw.split()))


def solve(tok):
    out = []
    p = 1
    for _ in range(tok[0]):
        n = tok[p]
        m = tok[p + 1]
        s = tok[p + 2]
        p += 3
        hubs = tok[p:p + s]
        p += s
        e = p + 3 * m
        adj = [[] for _ in range(n)]
        for u, v, w in zip(tok[p:e:3], tok[p + 1:e:3], tok[p + 2:e:3]):
            adj[u].append((v, w))
        p = e
        dist = [INF] * n
        for h in hubs:
            dist[h] = 0
        heap = sorted(hubs)         # packed (0, hub): already a heap
        while heap:
            x = heappop(heap)
            u = x & 8191
            d = x >> 13
            if d > dist[u]:
                continue
            for v, w in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    heappush(heap, nd << 13 | v)
        miss = dist.count(INF)
        out.append(f"{n - miss} {sum(dist) - miss * INF}\n")
    return "".join(out)


def main():
    gc.disable()
    ind = environ.get("MAKEFUN_INPUT_DIR") or "/input"
    outd = environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    for name in listdir(ind):
        if name.endswith(".in"):
            with open(ind + "/" + name, "rb") as f:
                tok = read_numbers(f.read())
            with open(outd + "/" + name[:-3] + ".out", "w") as f:
                f.write(solve(tok))


main()
