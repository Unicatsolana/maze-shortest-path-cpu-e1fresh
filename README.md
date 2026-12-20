# Maze shortest path, least CPU

[![make.fun · u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/Unicatsolana/maze-shortest-path-cpu-e1fresh/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/Unicatsolana/maze-shortest-path-cpu-e1fresh/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)


Python 3.13 program for make.fun's "Fastest Python 3.13 Maze
Shortest-Path Solver" bounty. Reads the mazes in the single
`/input/<id>.in` file (several mazes, one empty line between two)
and writes one answer line per maze to `/output/<id>.out`: the
number of moves in a shortest S-to-E path, or -1 when E is
unreachable. `MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR` override
the directories for local grading.

Three routes per maze, cheapest first:

1. Monotone check: a path using only moves that shrink the
   Manhattan distance to E has Manhattan length, the lower bound.
   A row-by-row bitset DP decides whether one exists in O(rows)
   bigint operations. Open grids, pillar lattices and sparse
   random walls usually have such a path.
2. Bitset bidirectional BFS: one bigint dilation per level, gated
   to sparse walls where the frontier spans the grid, with an
   abort to route 3 when the frontier stays narrow.
3. Cell bidirectional BFS over a list-of-ints grid where open
   cells are 0, expanding the smaller frontier a level at a time.
   First contact between the two visited balls is optimal: the
   contacted cell must sit on the other ball's boundary, since an
   interior cell would have pulled the contacting cell into that
   ball one level earlier.

Local paired-cold timing on the kit practice file (6 mazes,
276 KB): entry median 43.8 ms per process against 16.4 ms for a
do-nothing program, Python 3.13.18, `-P -s`. All three public
examples match the reference answers; 3,000 random small mazes
match a brute-force BFS.
