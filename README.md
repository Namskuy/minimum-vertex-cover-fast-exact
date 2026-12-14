# Minimum Vertex Cover: Fast Exact Graph Kernel

[![make.fun](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![rank](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/Namskuy/minimum-vertex-cover-fast-exact/rank.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![reward](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/Namskuy/minimum-vertex-cover-fast-exact/reward.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)

Entry for the make.fun bounty
[Minimum Vertex Cover: Fast Exact Graph Kernel](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd):
given a batch of graphs on at most 40 vertices (edge lines may repeat or
be reversed), print the size of a minimum vertex cover of each, exactly,
as fast as possible. Python 3.13, standard library only, single file
`main.py`, reads `/input/<id>.in` (or `$MAKEFUN_INPUT_DIR`) and writes
`/output/<id>.out` (or `$MAKEFUN_OUTPUT_DIR`).

## Algorithm

Kernel first, then clique search on the complement:

1. **Bitmask adjacency.** Neighbourhoods are Python-int bitmasks, so
   duplicate and reversed edge lines collapse for free and isolated
   vertices drop out (they never join a cover).
2. **Components.** The maximum independent set size alpha adds over
   connected components; the answer is `|non-isolated| - alpha`.
3. **Kernelization.** A vertex of degree at most 1, or a degree-2 vertex
   whose neighbours are adjacent, belongs to some maximum independent
   set: take it and delete its closed neighbourhood, repeat to a fixed
   point. Trees, forests, crowns and planted attachments shrink to
   nothing or to a small hard core before any search runs.
4. **Complement MCQ.** On each remaining core, `alpha(G)` equals the
   clique number of the complement graph, found with a Tomita-style
   maximum-clique branch and bound: a greedy colouring of the
   complement (bitset colour classes, each a clique of G) bounds the
   search, seeded by a min-degree greedy independent set incumbent.
   The colouring bound stays strong from sparse regular graphs (dense
   complement) to near-complete graphs (sparse complement), so one
   core solver covers every density with no dispatch heuristics.

Deterministic output, byte-identical across runs.

## Local results

Public examples 3/3 byte-identical to the kit references. On synthetic
64-graph batches shaped like the hidden tests (random regular, medium,
sparse, dense, planted/crown, bipartite/forest, symmetric, traps,
duplicate-heavy format), worst batch about 0.07-0.11 s wall including
Python start-up on the build machine, against a 1.9 s per-test cap. Exactness
checked against brute force on small graphs, known values (Kneser
K(7,2)/K(8,2), Petersen, Paley, Mycielski, 5-cube, complete multipartite)
and an independent reference formulation on thousands of graphs.
