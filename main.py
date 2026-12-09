import gc
import os
from heapq import heappush, heappop

gc.disable()

# Shortest Path Blitz: packed-key heapq Dijkstra, one run per distinct
# source, early stop once that source's targets are settled. When every
# edge weight is small (max <= 64) a cyclic-bucket Dial search replaces
# the heap: same exact distances, no log factor, big win on tie-heavy
# graphs. Exact integers throughout (no floats anywhere).


def main():
    # The grader mounts the case at /input and takes answers from
    # /output; the local process driver instead names those directories
    # through MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR (same values in a
    # container), so honour the variables with the paths as fallback.
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    names = os.listdir(in_dir)
    name = names[0]
    cid = name[:-3] if name.endswith(".in") else name.rsplit(".", 1)[0]
    with open(in_dir + "/" + name, "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    n = nums[0]
    m = nums[1]
    q = nums[2]
    out = [-1] * q

    if m == 0:
        # No edges: only s == t answers 0, everything else -1.
        base = 3
        res = []
        ap = res.append
        for i in range(q):
            s = nums[base + 2 * i]
            t = nums[base + 2 * i + 1]
            ap("0" if s == t else "-1")
        with open(out_dir + "/" + cid + ".out", "wb") as f:
            f.write(("\n".join(res) + "\n").encode())
        return

    # Adjacency: one flat list per node of packed ints (w << 15) | v.
    # N <= 25000 < 2**15, so the low 15 bits hold the neighbour exactly.
    adj = [[] for _ in range(n)]
    maxw = 0
    ap = [a.append for a in adj]
    for u, v, w in zip(nums[3:3+3*m:3], nums[4:3+3*m:3], nums[5:3+3*m:3]):
        if w > maxw:
            maxw = w
        ap[u]((w << 15) | v)

    # Group queries by source, then by target (dedupes repeated pairs).
    # s == t is answered 0 immediately and never enters a search.
    base = 3 + 3 * m
    groups = {}
    for i, (s, t) in enumerate(zip(nums[base::2], nums[base + 1::2])):
        if s == t:
            out[i] = 0
            continue
        d = groups.get(s)
        if d is None:
            groups[s] = {t: [i]}
        else:
            lst = d.get(t)
            if lst is None:
                d[t] = [i]
            else:
                lst.append(i)
    del nums
    # Per-source Dijkstra state, reused across sources with token marks
    # and a touched list (dist reset only for nodes a source reached),
    # so no O(N) list is rebuilt per source (matters when sources are
    # numerous and each reach is small). INF = 2**62 exceeds any real
    # path total (<= 24999 * 10**12 < 2.5 * 10**16).
    INF = 1 << 62
    dist = [INF] * n
    tmark = [0] * n
    cur = 0
    push = heappush
    pop = heappop
    use_dial = maxw <= 64
    if use_dial:
        nb = maxw + 1
        buckets = [[] for _ in range(nb)]

    for s, d in groups.items():
        cur += 1
        for t in d:
            tmark[t] = cur
        need = len(d)
        if not adj[s]:
            continue
        dist[s] = 0
        touched = [s]
        tap = touched.append
        if use_dial:
            for b in buckets:
                b.clear()
            buckets[0].append(s)
            pend = 1
            curd = 0
            idx = 0
            while pend and need:
                b = buckets[idx]
                while b:
                    u = b.pop()
                    pend -= 1
                    if dist[u] != curd:
                        continue
                    if tmark[u] == cur:
                        for ix in d[u]:
                            out[ix] = curd
                        need -= 1
                        if need == 0:
                            break
                    au = adj[u]
                    for e in au:
                        nd = curd + (e >> 15)
                        v = e & 32767
                        dv = dist[v]
                        if nd < dv:
                            if dv == INF:
                                tap(v)
                            dist[v] = nd
                            buckets[nd % nb].append(v)
                            pend += 1
                if not need or not pend:
                    break
                curd += 1
                idx += 1
                if idx == nb:
                    idx = 0
                while not buckets[idx]:
                    curd += 1
                    idx += 1
                    if idx == nb:
                        idx = 0
        else:
            h = [s]
            while h:
                key = pop(h)
                dd = key >> 15
                u = key & 32767
                if dd != dist[u]:
                    continue
                if tmark[u] == cur:
                    for ix in d[u]:
                        out[ix] = dd
                    need -= 1
                    if need == 0:
                        break
                au = adj[u]
                for e in au:
                    nd = dd + (e >> 15)
                    v = e & 32767
                    dv = dist[v]
                    if nd < dv:
                        if dv == INF:
                            tap(v)
                        dist[v] = nd
                        push(h, (nd << 15) | v)
        for v in touched:
            dist[v] = INF

    with open(out_dir + "/" + cid + ".out", "wb") as f:
        f.write(("\n".join(map(str, out)) + "\n").encode())


main()
