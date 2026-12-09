# Shortest Path Blitz — Fastest Solver

[![make.fun](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/jehan771/shortest-path-blitz-2c8a/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/jehan771/shortest-path-blitz-2c8a/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

Entry for [Shortest Path Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
— Python 3.13, standard library only, single `main.py`.

## How it works

Reads `/input/<id>.in`, writes exact shortest-path answers to
`/output/<id>.out` (one line per query, `-1` when unreachable, `0` for
`s == t`). All arithmetic is exact integer — no floats, so answers past
2^53 stay exact.

- **Fast parsing:** whole file read as bytes, `list(map(int, data.split()))`.
- **Packed edges:** adjacency is a list per node of single ints
  `(w << 15) | v` (N ≤ 25000 < 2^15), so the Dijkstra inner loop does
  two cheap bit ops instead of tuple unpacking.
- **One search per distinct source**, queries grouped by source then
  target (repeated pairs are answered once), with early stop as soon
  as that source's targets are all settled.
- **Packed-key heap:** `heapq` entries are single ints
  `(dist << 15) | node`, not tuples.
- **Cyclic-bucket Dial** when the maximum edge weight is ≤ 64
  (the many-ties hidden test: weights 0/1/2 plus a few shortcuts):
  bucket `dist mod (maxW+1)`, no log factor.
- **Cheap per-source state:** distances live in one list with
  `INF = 2**62` and a touched list for reset — no O(N) rebuild per
  source, which matters for the many-sources test (291 sources).
  Target membership uses a token-marked list, not a set.
- `gc.disable()` — the run allocates a lot of small objects and never
  needs a collection cycle.

## Local results (this machine, work-only CPU, best of 9)

| case | v1 packed-heapq | final |
| --- | --- | --- |
| p1-practice (13k nodes, 3 sources) | ~80 ms | ~78 ms |
| random sparse 15k/30k, 2 sources | ~75 ms | ~77 ms |
| chain 20k, weights 10^11–10^12 | ~74 ms | ~84 ms |
| fan-out 21k/52k | ~112 ms | ~120 ms |
| many ties 0/1/2 (+8 shortcuts ≤ 64) | ~91 ms | ~80 ms |
| many sources (291, small comps) | ~44 ms | ~44 ms |
| repeated pairs (50k queries, 25 pairs) | ~173 ms | ~167 ms |
| road grid 12k | ~60 ms | ~61 ms |

All 4 public examples pass, all 8 synthetic hidden-like cases match an
independent per-source Dijkstra oracle byte for byte, and repeated runs
are byte-identical (deterministic).

## License

MIT — see [LICENSE](LICENSE).
