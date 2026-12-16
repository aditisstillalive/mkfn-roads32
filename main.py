"""Multi-hub Dijkstra over up to 32 one-way road maps (stdlib only).

Reads $MAKEFUN_INPUT_DIR/<id>.in (default /input), writes one line per map
"<reachable count> <sum of distances>" to $MAKEFUN_OUTPUT_DIR/<id>.out
(default /output).  Only builtin C modules are imported (no .py compile).
"""
from _heapq import heappush, heappop
from os import environ, listdir


def solve(tok):
    INF = 1 << 62
    t = tok[0]
    p = 1
    out = []
    for _ in range(t):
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
        heap = sorted(hubs)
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
        unreached = dist.count(INF)
        out.append(f"{n - unreached} {sum(dist) - unreached * INF}")
    return out


def main():
    ind = environ.get("MAKEFUN_INPUT_DIR") or "/input"
    outd = environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    for name in listdir(ind):
        if not name.endswith(".in"):
            continue
        with open(ind + "/" + name, "rb") as f:
            tok = list(map(int, f.read().split()))
        with open(outd + "/" + name[:-3] + ".out", "w") as f:
            f.write("\n".join(solve(tok)) + "\n")


main()
