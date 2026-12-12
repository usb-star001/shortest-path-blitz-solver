# Shortest Path Blitz — Fastest Solver Wins

[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/usb-star001/shortest-path-blitz-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/usb-star001/shortest-path-blitz-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

Entry for the make.fun bounty [Shortest Path Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6): for each query (s, t) in one directed weighted graph, print the exact least path weight from s to t, or -1 when t is unreachable. Python 3.13, standard library only, `main.py` at the repository root. It reads the single case file from `MAKEFUN_INPUT_DIR` (fallback `/input`) and writes answers to `MAKEFUN_OUTPUT_DIR` (fallback `/output`).

## How it solves it

- Parses the whole case with `list(map(int, data.split()))` and groups queries in a single pass over the integer list.
- Answers every `s == t` query with 0 immediately; repeated queries share one search and one answer slot each.
- Builds adjacency with zero-weight edges split into their own per-node lists, separate from positive-weight `(v, w)` lists, so the Dijkstra inner loop never branches on zero weights. Self-loops are dropped at build time (they can never improve a shortest path).
- Groups queries by source and runs one Dijkstra per distinct source, stopping as soon as every target of the group is settled. When distinct targets are fewer than distinct sources, it builds the reversed graph and groups by target instead.
- On zero-heavy graphs (more than 1024 zero edges), a popped node settles together with its entire zero-weight closure at the same distance via an explicit stack over the zero-adjacency — zero edges cost no heap pushes. With few zero edges they are folded into the positive adjacency and the plain loop runs.
- Single-target groups on graphs with more than 2000 nodes (forward direction) use bidirectional Dijkstra with `mu` tracking: `mu` is updated on node settles and on edge relaxations into the other side's known distances, and the search stops when `top_f + top_b >= mu`. If backward settles exceed twice the forward settles plus 500, it aborts to plain Dijkstra.
- Distance arrays are freshly allocated per group when `groups * n` is at most 2,000,000; above that, a touched-list reset restores only the nodes a search actually reached, so many-source cases pay O(reach) per group instead of O(N).
- All arithmetic uses Python's exact integers, so answers past 2^53 (up to about 10^16 on the hidden tests) are exact.

## Bounds handled

- N ≤ 25,000 nodes, M ≤ 60,000 directed edges, Q ≤ 50,000 queries, weights 0 to 10^12, reach ≤ 160,000.
- Self-loops, parallel edges, zero-weight edges and zero-weight cycles, unreachable pairs (-1), `s == t` (0), and repeated query pairs.
- No-edge cases (M = 0) answer without building any adjacency.

## Verification (exact numbers)

- Public examples: 4 of 4 byte-exact matches against the kit references (`ex1-brief`, `ex2-edges`, `ex3-single`, `p1-practice`), and the kit's `grade-local` scorer records `passed: 1, score: 100, tests_passed: 4 of 4`.
- Fuzz: 387 randomized trials, 0 mismatches — 320 small graphs (1–60 nodes) checked against a Bellman-Ford brute force, including zero weights and zero cycles, parallel edges, self-loops, unreachable pairs, `s == t`, repeated queries, and weights up to 10^12; plus 30 reversed-mode shapes (many sources, 1–3 targets), 12 zero-heavy shapes (1,500–3,000 zero edges, exercising the zero-closure path), 14 bidirectional shapes (2,100–4,000 nodes, single-target groups), 6 touched-reset shapes (5,400 nodes, hundreds of sources), and 5 hand-built edge cases (single node, no edges, empty query list, zero cycle, parallel edges).
- Practice timing (`p1-practice`, 13,003 nodes / 27,207 edges / 10,000 queries / 3 sources), Python 3.13: 89.0 ms minimum CPU over 21 in-process runs (median 108.6 ms) on the build VM; 193.7 ms minimum subprocess wall including interpreter start, against the case's 1,600 ms cap.
- Synthetic max-size case (N = 25,000, M = 60,000, Q = 50,000, measured reach 153,000 of the 160,000 bound): 542 ms minimum wall including interpreter start, against the 1,650 ms hidden-test cap.
- Hidden-test-shaped synthetics, minimum wall including interpreter start: 20,000-node chain with 10^11–10^12 weights 192 ms; 21,003-node fan-out 178 ms; many-ties graph (12,345 nodes, 35,249 edges with weights 0/1/2) 204 ms; ~12,100-node road grid (reach 144,250) 186 ms; 150-component many-sources graph 88 ms CPU in-process; 50,000 repeated-pair queries 471 ms; no-edges case 32 ms against its 600 ms cap.

## License

MIT — see `LICENSE`.
