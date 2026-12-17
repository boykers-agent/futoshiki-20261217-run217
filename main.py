import os
import sys

# Futoshiki solver: bitmask domains, queue-driven propagation
# (singleton elimination in row/column, inequality bound trimming
# through empty cells), hidden singles in rows/columns, and
# branching on the cell with fewest remaining values (MRV).


def solve_puzzle(n, grid, ineq):
    m = n * n
    full = (1 << n) - 1
    peers = []
    for i in range(m):
        r, c = divmod(i, n)
        ps = [r * n + cc for cc in range(n) if cc != c]
        ps += [rr * n + c for rr in range(n) if rr != r]
        peers.append(ps)
    less = [[] for _ in range(m)]     # less[i]: cells that must be > i
    greater = [[] for _ in range(m)]  # greater[i]: cells that must be < i
    for a, b in ineq:
        less[a].append(b)
        greater[b].append(a)
    units = []
    for r in range(n):
        units.append([r * n + c for c in range(n)])
    for c in range(n):
        units.append([r * n + c for r in range(n)])
    degree = [len(less[i]) + len(greater[i]) for i in range(m)]

    # Static bounds from inequality chains: lo[i] = length of the
    # longest chain ending at i, hi[i] = n - longest chain starting
    # at i.  Computed by relaxation (the graph is acyclic).
    lo = [1] * m
    hi = [n] * m
    for _ in range(n):
        changed = False
        for a, b in ineq:
            if lo[b] < lo[a] + 1:
                lo[b] = lo[a] + 1
                changed = True
            if hi[a] > hi[b] - 1:
                hi[a] = hi[b] - 1
                changed = True
        if not changed:
            break

    dom = [0] * m
    for i in range(m):
        v = grid[i]
        if v:
            dom[i] = 1 << (v - 1)
        else:
            dom[i] = full & ~((1 << (lo[i] - 1)) - 1) & ((1 << hi[i]) - 1)

    # above_mask[k]: values > k ; below_mask[k]: values < k
    above_mask = [full ^ ((1 << k) - 1) for k in range(n + 1)]
    below_mask = [((1 << (k - 1)) - 1) if k >= 1 else 0 for k in range(n + 2)]

    def propagate(dom, stack):
        inq = bytearray(m)
        for i in stack:
            inq[i] = 1
        while True:
            while stack:
                i = stack.pop()
                inq[i] = 0
                d = dom[i]
                if not d:
                    return False
                if d & (d - 1) == 0:
                    bit = d
                    for p in peers[i]:
                        dp = dom[p]
                        if dp & bit:
                            if dp == bit:
                                return False
                            dp &= ~bit
                            if not dp:
                                return False
                            dom[p] = dp
                            if not inq[p]:
                                inq[p] = 1
                                stack.append(p)
                # i < j  =>  j > min(i)
                keep = above_mask[(d & -d).bit_length()]
                for j in less[i]:
                    dj = dom[j]
                    nd = dj & keep
                    if nd != dj:
                        if not nd:
                            return False
                        dom[j] = nd
                        if not inq[j]:
                            inq[j] = 1
                            stack.append(j)
                # j < i  =>  j < max(i)
                keep = below_mask[d.bit_length()]
                for j in greater[i]:
                    dj = dom[j]
                    nd = dj & keep
                    if nd != dj:
                        if not nd:
                            return False
                        dom[j] = nd
                        if not inq[j]:
                            inq[j] = 1
                            stack.append(j)
            # Hidden singles: a value that fits in only one cell of a
            # row/column must go there.
            found = False
            for unit in units:
                count = [0] * n
                where = [0] * n
                for i in unit:
                    d = dom[i]
                    while d:
                        b = d & -d
                        v = b.bit_length() - 1
                        count[v] += 1
                        where[v] = i
                        d ^= b
                for v in range(n):
                    if count[v] == 0:
                        return False
                    if count[v] == 1:
                        i = where[v]
                        bit = 1 << v
                        if dom[i] != bit:
                            if dom[i] & (dom[i] - 1) == 0:
                                # Already forced to another value in
                                # this sweep: contradiction.
                                return False
                            dom[i] = bit
                            found = True
                            if not inq[i]:
                                inq[i] = 1
                                stack.append(i)
            if not found:
                return True

    sys.setrecursionlimit(10000)

    def search(dom):
        # Pick the unresolved cell with fewest values (tie: most
        # inequality neighbours).
        best = -1
        best_key = 1000
        for i in range(m):
            d = dom[i]
            if d & (d - 1):
                key = d.bit_count() * 16 - degree[i]
                if key < best_key:
                    best_key = key
                    best = i
        if best < 0:
            return dom
        d = dom[best]
        while d:
            b = d & -d
            d ^= b
            child = dom[:]
            child[best] = b
            if propagate(child, [best]):
                res = search(child)
                if res is not None:
                    return res
        return None

    if not propagate(dom, list(range(m))):
        return None
    return search(dom)


def run(data):
    it = iter(data.split())
    try:
        t = int(next(it))
    except StopIteration:
        return b""
    nums = list(map(int, it))
    pos = 0
    out_lines = []
    for _ in range(t):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        grid = nums[pos:pos + n * n]
        pos += n * n
        ineq = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos], nums[pos + 1], nums[pos + 2], nums[pos + 3]
            pos += 4
            ineq.append((r1 * n + c1, r2 * n + c2))
        dom = solve_puzzle(n, grid, ineq)
        for r in range(n):
            base = r * n
            out_lines.append(" ".join(str(dom[base + c].bit_length())
                                      for c in range(n)))
    return ("\n".join(out_lines) + "\n").encode()


def main():
    # Grading: the single input file is /input/<id>.in and the answer
    # goes to /output/<id>.out, with stdin closed.  Run by hand, the
    # batch may instead arrive on stdin and the answer goes to stdout.
    try:
        names = [x for x in os.listdir("/input") if x.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = names[0]
        with open("/input/" + name, "rb") as f:
            data = f.read()
        result = run(data)
        os.makedirs("/output", exist_ok=True)
        with open("/output/" + name[:-3] + ".out", "wb") as f:
            f.write(result)
    else:
        data = sys.stdin.buffer.read()
        if data:
            sys.stdout.buffer.write(run(data))


if __name__ == "__main__":
    main()
