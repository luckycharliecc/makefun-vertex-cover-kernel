import os
import sys
sys.setrecursionlimit(10000)


def mis_size(adj, mask, memo):
    # Maximum independent set size of the subgraph induced by mask.
    # Reductions: isolated vertices are all taken; a leaf is taken
    # (removing it and its only neighbour). Otherwise branch on a
    # vertex of maximum degree: take it, or drop it.
    got = memo.get(mask)
    if got is not None:
        return got
    total = 0
    m = mask
    while m:
        # Scan for reductions and the maximum-degree vertex.
        best_v = -1
        best_d = 1
        scan = m
        reduced = False
        while scan:
            lsb = scan & -scan
            v = lsb.bit_length() - 1
            scan ^= lsb
            d = (adj[v] & m).bit_count()
            if d == 0:
                total += 1
                m ^= lsb
                reduced = True
            elif d == 1:
                total += 1
                m &= ~(lsb | (adj[v] & m))
                reduced = True
                break
            elif d > best_d:
                best_d = d
                best_v = v
        if reduced:
            continue
        if not m:
            break
        # Split into connected components when the graph falls apart:
        # solving parts separately is much cheaper than branching whole.
        lsb = m & -m
        comp = lsb
        frontier = lsb
        while frontier:
            nxt = 0
            f = frontier
            while f:
                b = f & -f
                f ^= b
                nxt |= adj[b.bit_length() - 1]
            frontier = nxt & m & ~comp
            comp |= frontier
        if comp != m:
            total += mis_size(adj, comp, memo) + mis_size(adj, m ^ comp, memo)
            break
        v = best_v
        bit = 1 << v
        take = 1 + mis_size(adj, m & ~(bit | adj[v]), memo)
        drop = mis_size(adj, m ^ bit, memo)
        total += take if take >= drop else drop
        break
    memo[mask] = total
    return total


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    it = iter(nums)
    t = next(it)
    out = []
    for _ in range(t):
        n = next(it)
        m = next(it)
        adj = [0] * n
        for _ in range(m):
            u = next(it)
            v = next(it)
            adj[u] |= 1 << v
            adj[v] |= 1 << u
        full = (1 << n) - 1
        out.append(str(n - mis_size(adj, full, {})))
    return "\n".join(out) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = sorted(os.listdir(in_dir))
    for name in names:
        if not name.endswith(".in"):
            continue
        with open(os.path.join(in_dir, name), "rb") as fh:
            data = fh.read()
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as fh:
            fh.write(solve(data))


if __name__ == "__main__":
    main()
