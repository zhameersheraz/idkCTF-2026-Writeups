#!/usr/bin/env python3
"""Dead Reckoning - idktheCTF 2026 (programming, 200 pts, author Zemi)

Undirected weighted graph, one express pass usable on at most one road; that
road then costs floor(weight / 2) instead of weight.  Find the cheapest route
from s to t, or -1 if t is unreachable.

Solution: Dijkstra on the layered state space (node, pass_used), i.e. 2*(n+1)
states.  From (u, 0) an edge (u, v, w) goes to (v, 0) at cost w or to (v, 1)
at cost w // 2; from (u, 1) it only goes to (v, 1) at cost w.  The answer is
min(dist[(t, 0)], dist[(t, 1)]).  All costs are non-negative, so Dijkstra is
correct; O((n + m) log n) time and O(n + m) memory.
"""
import heapq
import sys


def main():
    data = sys.stdin.buffer.read().split()
    n, m, s, t = int(data[0]), int(data[1]), int(data[2]), int(data[3])
    adj = [[] for _ in range(n + 1)]
    p = 4
    for _ in range(m):
        u, v, w = int(data[p]), int(data[p + 1]), int(data[p + 2])
        p += 3
        adj[u].append((v, w))
        adj[v].append((u, w))
    INF = float("inf")
    dist = [INF] * (2 * (n + 1))
    dist[s * 2] = 0
    pq = [(0, s * 2)]
    while pq:
        d, st = heapq.heappop(pq)
        if d > dist[st]:
            continue
        u, used = st >> 1, st & 1
        for v, w in adj[u]:
            nd = d + w
            ns = v * 2 + used
            if nd < dist[ns]:
                dist[ns] = nd
                heapq.heappush(pq, (nd, ns))
            if not used:
                nd = d + w // 2
                ns = v * 2 + 1
                if nd < dist[ns]:
                    dist[ns] = nd
                    heapq.heappush(pq, (nd, ns))
    ans = min(dist[t * 2], dist[t * 2 + 1])
    print(-1 if ans == INF else ans)


main()
