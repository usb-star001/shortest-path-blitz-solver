import os
import gc
from heapq import heappop, heappush

INF = 1 << 62


def dijkstra_plain(src, need, ntargets, pos, dist, touched):
    # Heap Dijkstra over positive edges only, early stop when all targets settled.
    dist[src] = 0
    if touched is not None:
        touched.append(src)
    heap = [(0, src)]
    remaining = ntargets
    push = heappush
    pop = heappop
    inf = INF
    while heap:
        d, u = pop(heap)
        if d != dist[u]:
            continue
        if need[u]:
            remaining -= 1
            if remaining == 0:
                break
        for v, w in pos[u]:
            nd = d + w
            if nd < dist[v]:
                if touched is not None and dist[v] == inf:
                    touched.append(v)
                dist[v] = nd
                push(heap, (nd, v))


def dijkstra_zero(src, need, ntargets, pos, zero, dist, done, touched):
    # Heap Dijkstra where a popped node settles together with its whole
    # zero-weight closure at the same distance (explicit stack, no heap
    # pushes for zero edges). Nodes without zero out-edges skip the stack.
    dist[src] = 0
    if touched is not None:
        touched.append(src)
    heap = [(0, src)]
    remaining = ntargets
    push = heappush
    pop = heappop
    inf = INF
    while heap:
        d, u = pop(heap)
        if done[u] or d != dist[u]:
            continue
        done[u] = 1
        if need[u]:
            remaining -= 1
            if remaining == 0:
                return
        for v, w in pos[u]:
            nd = d + w
            if nd < dist[v]:
                if touched is not None and dist[v] == inf:
                    touched.append(v)
                dist[v] = nd
                push(heap, (nd, v))
        zu = zero[u]
        if zu:
            stack = list(zu)
            while stack:
                y = stack.pop()
                if done[y] or dist[y] < d:
                    continue
                if touched is not None and dist[y] == inf:
                    touched.append(y)
                dist[y] = d
                done[y] = 1
                if need[y]:
                    remaining -= 1
                    if remaining == 0:
                        return
                for v, w in pos[y]:
                    nd = d + w
                    if nd < dist[v]:
                        if touched is not None and dist[v] == inf:
                            touched.append(v)
                        dist[v] = nd
                        push(heap, (nd, v))
                zy = zero[y]
                if zy:
                    stack.extend(zy)


def bidirectional(src, tgt, pos, zero, rpos, rzero, dist_f, dist_b,
                  touched_f, touched_b):
    # Bidirectional Dijkstra for a single target. Returns the exact distance
    # (INF if unreachable), or None if the backward search is doing far more
    # work than the forward one and the caller should fall back to plain.
    inf = INF
    dist_f[src] = 0
    dist_b[tgt] = 0
    if touched_f is not None:
        touched_f.append(src)
        touched_b.append(tgt)
    hf = [(0, src)]
    hb = [(0, tgt)]
    mu = inf
    settled_f = 0
    settled_b = 0
    push = heappush
    pop = heappop
    while hf and hb:
        while hf and hf[0][0] != dist_f[hf[0][1]]:
            pop(hf)
        while hb and hb[0][0] != dist_b[hb[0][1]]:
            pop(hb)
        if not hf or not hb:
            break
        top_f = hf[0][0]
        top_b = hb[0][0]
        if top_f + top_b >= mu:
            break
        if top_f <= top_b:
            d, u = pop(hf)
            settled_f += 1
            db_u = dist_b[u]
            if db_u != inf and d + db_u < mu:
                mu = d + db_u
            for v, w in pos[u]:
                nd = d + w
                if nd < dist_f[v]:
                    if touched_f is not None and dist_f[v] == inf:
                        touched_f.append(v)
                    dist_f[v] = nd
                    push(hf, (nd, v))
                db_v = dist_b[v]
                if db_v != inf and nd + db_v < mu:
                    mu = nd + db_v
            for v in zero[u]:
                if d < dist_f[v]:
                    if touched_f is not None and dist_f[v] == inf:
                        touched_f.append(v)
                    dist_f[v] = d
                    push(hf, (d, v))
                db_v = dist_b[v]
                if db_v != inf and d + db_v < mu:
                    mu = d + db_v
        else:
            d, x = pop(hb)
            settled_b += 1
            if settled_b > 2 * settled_f + 500:
                return None
            df_x = dist_f[x]
            if df_x != inf and df_x + d < mu:
                mu = df_x + d
            for u, w in rpos[x]:
                nd = d + w
                if nd < dist_b[u]:
                    if touched_b is not None and dist_b[u] == inf:
                        touched_b.append(u)
                    dist_b[u] = nd
                    push(hb, (nd, u))
                df_u = dist_f[u]
                if df_u != inf and df_u + nd < mu:
                    mu = df_u + nd
            for u in rzero[x]:
                if d < dist_b[u]:
                    if touched_b is not None and dist_b[u] == inf:
                        touched_b.append(u)
                    dist_b[u] = d
                    push(hb, (d, u))
                df_u = dist_f[u]
                if df_u != inf and df_u + d < mu:
                    mu = df_u + d
    return mu


def main():
    gc.disable()
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    names = os.listdir(in_dir)
    case = None
    for name in names:
        if name.endswith(".in"):
            case = name
            break
    if case is None:
        case = names[0]
    with open(os.path.join(in_dir, case), "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    n = nums[0]
    m = nums[1]
    q = nums[2]
    ans = [-1] * q

    # Single pass over the queries: answer s == t at once, group the rest.
    qbase = 3 + 3 * m
    groups = {}
    src_set = set()
    tgt_set = set()
    for qi in range(q):
        s = nums[qbase + 2 * qi]
        t = nums[qbase + 2 * qi + 1]
        if s == t:
            ans[qi] = 0
        else:
            src_set.add(s)
            tgt_set.add(t)
            g = groups.get(s)
            if g is None:
                groups[s] = [(t, qi)]
            else:
                g.append((t, qi))

    if groups and m > 0:
        reversed_mode = len(tgt_set) < len(src_set)
        if reversed_mode:
            rgroups = {}
            for s, lst in groups.items():
                for t, qi in lst:
                    g = rgroups.get(t)
                    if g is None:
                        rgroups[t] = [(s, qi)]
                    else:
                        g.append((s, qi))
            groups = rgroups

        # Build adjacency in the search direction, zero edges split out.
        pos = [[] for _ in range(n)]
        zero = [[] for _ in range(n)]
        papp = [lst.append for lst in pos]
        zapp = [lst.append for lst in zero]
        has_zero = False
        zero_count = 0
        idx = 3
        if reversed_mode:
            for _ in range(m):
                u = nums[idx]
                v = nums[idx + 1]
                w = nums[idx + 2]
                idx += 3
                if u == v:
                    continue
                if w:
                    papp[v]((u, w))
                else:
                    zapp[v](u)
                    has_zero = True
                    zero_count += 1
        else:
            for _ in range(m):
                u = nums[idx]
                v = nums[idx + 1]
                w = nums[idx + 2]
                idx += 3
                if u == v:
                    continue
                if w:
                    papp[u]((v, w))
                else:
                    zapp[u](v)
                    has_zero = True
                    zero_count += 1
        del nums, papp, zapp
        if has_zero and zero_count <= 1024:
            # Few zero edges: folding them into the positive adjacency and
            # running the plain loop beats the zero-closure bookkeeping.
            # The closure path stays for zero-heavy graphs.
            for a in range(n):
                za = zero[a]
                if za:
                    pa = pos[a]
                    for b in za:
                        pa.append((b, 0))
            zero = [()] * n
            has_zero = False

        ngroups = len(groups)
        touched_mode = ngroups * n > 2000000
        dist = None
        done = None
        need = None
        dist_b = None
        rpos = None
        rzero = None
        if touched_mode:
            dist = [INF] * n
            done = bytearray(n)
            need = bytearray(n)

        for src, lst in groups.items():
            tmap = {}
            for t, qi in lst:
                e = tmap.get(t)
                if e is None:
                    tmap[t] = [qi]
                else:
                    e.append(qi)

            if touched_mode:
                touched = []
                touched_b = []
            else:
                dist = [INF] * n
                done = bytearray(n)
                need = bytearray(n)
                touched = None
                touched_b = None
            for t in tmap:
                need[t] = 1
            ntargets = len(tmap)

            use_bi = (not reversed_mode) and n > 2000 and len(tmap) == 1
            if use_bi:
                if rpos is None:
                    rpos = [[] for _ in range(n)]
                    rzero = [[] for _ in range(n)]
                    for a in range(n):
                        for b, w in pos[a]:
                            rpos[b].append((a, w))
                        for b in zero[a]:
                            rzero[b].append(a)
                if dist_b is None:
                    dist_b = [INF] * n
                tgt = next(iter(tmap))
                result = bidirectional(src, tgt, pos, zero, rpos, rzero,
                                       dist, dist_b, touched, touched_b)
                if result is None:
                    # Backward search ran away: reset and run plain Dijkstra.
                    if touched_mode:
                        for x in touched:
                            dist[x] = INF
                            done[x] = 0
                        for x in touched_b:
                            dist_b[x] = INF
                        touched = []
                        touched_b = []
                    else:
                        dist = [INF] * n
                        done = bytearray(n)
                        dist_b = [INF] * n
                    if has_zero:
                        dijkstra_zero(src, need, ntargets, pos, zero, dist, done, touched)
                    else:
                        dijkstra_plain(src, need, ntargets, pos, dist, touched)
                    d = dist[tgt]
                    val = d if d != INF else -1
                else:
                    val = result if result != INF else -1
                for qi in tmap[tgt]:
                    ans[qi] = val
                if touched_mode:
                    for x in touched:
                        dist[x] = INF
                        done[x] = 0
                    for x in touched_b:
                        dist_b[x] = INF
                    for t in tmap:
                        need[t] = 0
                else:
                    dist_b = [INF] * n
            else:
                if has_zero:
                    dijkstra_zero(src, need, ntargets, pos, zero, dist, done, touched)
                else:
                    dijkstra_plain(src, need, ntargets, pos, dist, touched)
                for t, qis in tmap.items():
                    d = dist[t]
                    val = d if d != INF else -1
                    for qi in qis:
                        ans[qi] = val
                if touched_mode:
                    for x in touched:
                        dist[x] = INF
                        done[x] = 0
                    for t in tmap:
                        need[t] = 0

    out_name = case[:-3] + ".out" if case.endswith(".in") else case + ".out"
    text = "\n".join(map(str, ans))
    if text:
        text += "\n"
    with open(os.path.join(out_dir, out_name), "w") as f:
        f.write(text)


if __name__ == "__main__":
    main()
