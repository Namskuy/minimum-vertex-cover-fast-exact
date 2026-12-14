"""Minimum Vertex Cover: Fast Exact Graph Kernel.

Exact solver for batches of graphs on at most 40 vertices.

Idea (kernel first, then clique search on the complement):
  1. Adjacency as Python-int bitmasks; duplicate/reversed edge lines
     collapse for free. Isolated vertices never join a cover.
  2. Split into connected components; alpha (max independent set size)
     adds over components, and tau = |non-isolated| - alpha.
  3. Kernelize each component: a vertex of degree <= 1, or a degree-2
     vertex whose neighbours are adjacent, belongs to some maximum
     independent set -- take it and delete its closed neighbourhood.
     Repeat to a fixed point. Trees, forests, crowns and planted
     attachments shrink to nothing or to a small hard core.
  4. On each remaining core, alpha(G) = omega(complement of G), found
     with a Tomita-style maximum-clique branch and bound whose bound
     is a greedy colouring of the complement (bitset colour classes),
     seeded with a min-degree greedy independent set as incumbent.
     The colouring bound stays strong from sparse regular graphs
     (dense complement) to near-complete graphs (sparse complement),
     so one core solver covers every density without dispatching.

Deterministic: fixed vertex order everywhere, same bytes every run.
Standard library only; reads MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR
with /input and /output fallbacks.
"""

import os


def greedy_alpha(adj, rest):
    """Size of a min-degree greedy independent set inside `rest`."""
    cnt = 0
    while rest:
        pick = -1
        pick_deg = 99
        m = rest
        while m:
            b = m & -m
            v = b.bit_length() - 1
            m ^= b
            d = (adj[v] & rest).bit_count()
            if d < pick_deg:
                pick_deg = d
                pick = v
                if d == 0:
                    break
        cnt += 1
        rest &= ~((1 << pick) | adj[pick])
    return cnt


def core_alpha(adj, comp):
    """alpha of one kernel core = max clique of its complement (MCQ)."""
    adjc = [0] * len(adj)
    m = comp
    while m:
        b = m & -m
        v = b.bit_length() - 1
        m ^= b
        adjc[v] = comp & ~adj[v] & ~b
    best = [greedy_alpha(adj, comp)]

    # adjc/best bound as defaults: local lookup beats closure cells in
    # the hot recursion (measured; buffer reuse and a local-search
    # incumbent both lost on the bench and were rejected).
    def expand(depth, cand, adjc=adjc, best=best):
        # Greedy colouring of the complement induced on `cand`:
        # each colour class is a clique of G, so depth + colour
        # bounds any independent set reachable from here.
        order = []
        colours = []
        colour = 0
        uncoloured = cand
        while uncoloured:
            colour += 1
            avail = uncoloured
            while avail:
                b = avail & -avail
                v = b.bit_length() - 1
                order.append(v)
                colours.append(colour)
                uncoloured ^= b
                avail &= ~adjc[v]
                avail ^= b
        for i in range(len(order) - 1, -1, -1):
            if depth + colours[i] <= best[0]:
                return
            v = order[i]
            nxt = cand & adjc[v]
            if nxt:
                expand(depth + 1, nxt)
            elif depth + 1 > best[0]:
                best[0] = depth + 1
            cand ^= 1 << v

    expand(0, comp)
    return best[0]


def components(adj, alive):
    comps = []
    rest = alive
    while rest:
        seed = rest & -rest
        comp = seed
        frontier = seed
        while frontier:
            nxt = 0
            m = frontier
            while m:
                b = m & -m
                m ^= b
                nxt |= adj[b.bit_length() - 1]
            frontier = nxt & rest & ~comp
            comp |= frontier
        comps.append(comp)
        rest &= ~comp
    return comps


def kernel_alpha(adj, comp):
    """alpha of one component: kernel reductions, then MCQ on cores."""
    taken = 0
    rest = comp
    while True:
        m = rest
        reduced = False
        while m:
            b = m & -m
            v = b.bit_length() - 1
            m ^= b
            if not rest & b:
                continue
            nb = adj[v] & rest
            d = nb.bit_count()
            if d <= 1:
                taken += 1
                rest &= ~(b | adj[v])
                reduced = True
            elif d == 2:
                u = (nb & -nb).bit_length() - 1
                w = (nb ^ (1 << u)).bit_length() - 1
                if adj[u] >> w & 1:
                    taken += 1
                    rest &= ~(b | adj[v])
                    reduced = True
        if not rest or not reduced:
            break
    if rest:
        for core in components(adj, rest):
            taken += core_alpha(adj, core)
    return taken


def solve_one(adj):
    alive = 0
    for i, mask in enumerate(adj):
        if mask:
            alive |= 1 << i
    if not alive:
        return 0
    alpha = 0
    for comp in components(adj, alive):
        alpha += kernel_alpha(adj, comp)
    return alive.bit_count() - alpha


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = None
    for entry in os.listdir(in_dir):
        if entry.endswith(".in"):
            name = entry
            break
    with open(os.path.join(in_dir, name), "rb") as fh:
        nums = list(map(int, fh.read().split()))
    answers = []
    append = answers.append
    pos = 1
    for _ in range(nums[0]):
        n = nums[pos]
        m = nums[pos + 1]
        pos += 2
        adj = [0] * n
        for _ in range(m):
            u = nums[pos]
            v = nums[pos + 1]
            pos += 2
            adj[u] |= 1 << v
            adj[v] |= 1 << u
        append(str(solve_one(adj)))
    out_path = os.path.join(out_dir, name[:-3] + ".out")
    with open(out_path, "w") as fh:
        fh.write("\n".join(answers))
        fh.write("\n")


if __name__ == "__main__":
    main()
