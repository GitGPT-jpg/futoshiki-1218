"""Futoshiki solver: bitmask domains, constraint propagation, MRV search.

Input (one file in $MAKEFUN_INPUT_DIR, else stdin): T puzzles, each
'N K', N rows of givens (0 = empty), K inequalities 'r1 c1 r2 c2'
meaning grid[r1][c1] < grid[r2][c2].  Output: solved grids, N lines
of space-separated values per puzzle, to $MAKEFUN_OUTPUT_DIR/<id>.out
(or stdout when run by hand).
"""
import os
import sys

sys.setrecursionlimit(10000)


def propagate(dom, ctx):
    """Queue-driven propagation to a fixpoint; False on contradiction.

    dom[i] is a bitmask of possible values (bit v-1 <=> value v).  Only
    cells whose domain shrank are revisited: a single value leaves its
    row and column, and each inequality pushes the other cell's bound
    (the smaller cell stays below the larger one's maximum, the larger
    above the smaller one's minimum).  When the queue drains, hidden
    singles are forced: a value that fits in only one cell of a row or
    column goes there (seen-once / seen-twice masks find them cheaply).
    """
    n, peers, adj, units, lt_mask, gt_mask, full = ctx
    queue = list(range(n * n))
    in_queue = bytearray(b"\x01") * (n * n)
    while True:
        while queue:
            i = queue.pop()
            in_queue[i] = 0
            d = dom[i]
            if d == 0:
                return False
            if d & (d - 1) == 0:  # single value: remove from row/column
                nd = ~d
                for p in peers[i]:
                    if dom[p] & d:
                        dom[p] &= nd
                        if dom[p] == 0:
                            return False
                        if not in_queue[p]:
                            in_queue[p] = 1
                            queue.append(p)
            for other, i_is_smaller in adj[i]:
                if i_is_smaller:  # other > min(i)
                    keep = gt_mask[(d & -d).bit_length()]
                else:             # other < max(i)
                    keep = lt_mask[d.bit_length()]
                shrunk = dom[other] & keep
                if shrunk != dom[other]:
                    if shrunk == 0:
                        return False
                    dom[other] = shrunk
                    if not in_queue[other]:
                        in_queue[other] = 1
                        queue.append(other)
        forced = False
        for unit in units:
            once = twice = 0
            for i in unit:
                d = dom[i]
                twice |= once & d
                once |= d
            if once != full:  # some value fits nowhere in this row/column
                return False
            hidden = once & ~twice  # values fitting in exactly one cell
            while hidden:
                bit = hidden & -hidden
                hidden ^= bit
                for i in unit:
                    if dom[i] & bit:
                        if dom[i] != bit:
                            dom[i] = bit
                            forced = True
                            if not in_queue[i]:
                                in_queue[i] = 1
                                queue.append(i)
                        break
        if not forced:
            return True


def search(dom, ctx):
    if not propagate(dom, ctx):
        return None
    # Branch on the cell with the fewest remaining values (MRV),
    # breaking ties towards the cell in the most inequalities.
    adj = ctx[2]
    best, best_key = -1, None
    for i, d in enumerate(dom):
        c = d.bit_count()
        if c > 1:
            key = (c, -len(adj[i]))
            if best_key is None or key < best_key:
                best, best_key = i, key
    if best < 0:
        return dom
    d = dom[best]
    while d:
        bit = d & -d
        d ^= bit
        child = dom[:]
        child[best] = bit
        got = search(child, ctx)
        if got is not None:
            return got
    return None


_ctx_cache = {}


def context_for(n, ineqs):
    """Per-size tables (cached) plus this puzzle's inequality adjacency."""
    base = _ctx_cache.get(n)
    if base is None:
        peers = []
        for r in range(n):
            for c in range(n):
                peers.append(
                    [r * n + cc for cc in range(n) if cc != c]
                    + [rr * n + c for rr in range(n) if rr != r]
                )
        units = [[r * n + c for c in range(n)] for r in range(n)]
        units += [[r * n + c for r in range(n)] for c in range(n)]
        full = (1 << n) - 1
        # lt_mask[v]: values < v; gt_mask[v]: values > v (v in 1..n).
        lt_mask = [0] + [(1 << (v - 1)) - 1 for v in range(1, n + 1)]
        gt_mask = [full] + [full ^ ((1 << v) - 1) for v in range(1, n + 1)]
        base = (peers, units, lt_mask, gt_mask, full)
        _ctx_cache[n] = base
    peers, units, lt_mask, gt_mask, full = base
    adj = [[] for _ in range(n * n)]
    for a, b in ineqs:  # a < b
        adj[a].append((b, True))
        adj[b].append((a, False))
    return (n, peers, adj, units, lt_mask, gt_mask, full)


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    pos = 0
    t = nums[pos]
    pos += 1
    out_lines = []
    for _ in range(t):
        n, k = nums[pos], nums[pos + 1]
        pos += 2
        full = (1 << n) - 1
        dom = []
        for _i in range(n * n):
            v = nums[pos]
            pos += 1
            dom.append((1 << (v - 1)) if v else full)
        ineqs = []
        for _i in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]
            pos += 4
            ineqs.append((r1 * n + c1, r2 * n + c2))
        solved = search(dom, context_for(n, ineqs))
        vals = [d.bit_length() for d in solved]
        for r in range(n):
            out_lines.append(" ".join(map(str, vals[r * n:(r + 1) * n])))
    return ("\n".join(out_lines) + "\n").encode()


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        names = [f for f in os.listdir(in_dir) if f.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = sorted(names)[0]
        with open(os.path.join(in_dir, name), "rb") as fh:
            result = solve(fh.read())
        os.makedirs(out_dir, exist_ok=True)
        out_name = name[:-3] + ".out"
        with open(os.path.join(out_dir, out_name), "wb") as fh:
            fh.write(result)
    else:
        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
