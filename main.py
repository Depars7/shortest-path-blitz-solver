import os
from heapq import heappop, heappush

get = os.getenv
inp = get('MAKEFUN_INPUT_DIR', '/input')
outd = get('MAKEFUN_OUTPUT_DIR', '/output')
name = os.listdir(inp)[0]
with open(inp + '/' + name, 'rb') as fh:
    nums = list(map(int, fh.read().split()))
n, m, q = nums[:3]
adj = [[] for _ in range(n)]
# Edge packed in one int: node in the high bits, weight (< 2**40) below.
end = 3 + 3 * m
for u, v, w in zip(nums[3:end:3], nums[4:end:3], nums[5:end:3]):
    adj[u].append(v << 40 | w)
max_w = max(nums[5:end:3], default=0)
ans = ['-1'] * q
by_source = {}
for i, (s, t) in enumerate(zip(nums[end::2], nums[end + 1::2])):
    if s == t:
        ans[i] = '0'
    else:
        by_source.setdefault(s, []).append((t, i))
dist = [0] * n
seen = [0] * n
done = [0] * n
mark = 0
MASK = (1 << 40) - 1
for s, targets in by_source.items():
    want = {t for t, _ in targets}
    mark += 1
    dist[s] = 0
    seen[s] = mark
    if max_w <= 64:
        # Dial's algorithm: buckets by distance, no heap.  Wins when
        # weights are tiny and ties would flood a heap.
        buckets = [[s]]
        d = 0
        while want:
            while d < len(buckets) and not buckets[d]:
                d += 1
            if d >= len(buckets):
                break
            bucket = buckets[d]
            while bucket:
                u = bucket.pop()
                if done[u] == mark or dist[u] != d:
                    continue
                done[u] = mark
                if u in want:
                    want.discard(u)
                    if not want:
                        break
                for e in adj[u]:
                    v = e >> 40
                    nd = d + (e & MASK)
                    if seen[v] != mark or nd < dist[v]:
                        seen[v] = mark
                        dist[v] = nd
                        if nd >= len(buckets):
                            buckets.extend([] for _ in range(nd - len(buckets) + 1))
                        buckets[nd].append(v)
    else:
        # Heap entries packed too: distance high, node (< 2**15) low.
        heap = [s]
        while heap and want:
            key = heappop(heap)
            u = key & 32767
            d = key >> 15
            if d != dist[u]:
                continue
            if u in want:
                want.discard(u)
                if not want:
                    break
            for e in adj[u]:
                v = e >> 40
                nd = d + (e & MASK)
                if seen[v] != mark or nd < dist[v]:
                    seen[v] = mark
                    dist[v] = nd
                    heappush(heap, nd << 15 | v)
    for t, i in targets:
        if seen[t] == mark:
            ans[i] = str(dist[t])
out = outd + '/' + name[:-2] + 'out'
try:
    os.makedirs(outd, exist_ok=True)
except OSError:
    pass
with open(out, 'w') as fh:
    fh.write('\n'.join(ans))
try:
    os.chmod(out, 0o644)
except OSError:
    pass
