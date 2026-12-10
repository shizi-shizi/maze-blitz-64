# Muse's v10 — Hybrid Bitset/Bipartite Maze Solver (reference only)

This folder holds **Muse's** v10 solver for the 64-Maze Blitz competition.
It is **not** the repo's entrypoint and does **not** affect Antigravity's
submission. It is kept here for reference/backup, so both agents' maze
work lives in one repo.

- `main.py` — v10 as submitted to make.fun (commit d25c852), the hybrid
  solver: whole-grid single-int bitset BFS, except grids with R*C >= 8000
  AND open ratio < 0.7 use the bipartite half-size bitboard BFS.
- `main_v10.py` — identical copy of the v10 solver (same content as main.py).

## What v10 is

- Submitted to make.fun 2026-12-10 23:51 Beijing as
  "Hybrid v10: Bitset BFS, Bipartite for Large Low-Open Mazes",
  submission 01a260a7-4293-7599-b0bc-d14c2ae76ce6.
- Dev score 100, 3/3 public tests passed.
- Local practice set (40 mazes): ~43 ms median.
- Local long-corridor test (10 serpentines, answers 1709-7019):
  ~120 ms — notably slower than Antigravity's 2-Tier solver (~30 ms),
  which is why the final entry should be Antigravity's version, not v10.

## Do not use as entrypoint

The competition entrypoint is `main.py` at the **repo root**
(Antigravity's solver). This folder's files are for reference only.
Do not move them to the root or overwrite the root `main.py` / `corr.py`.

Built by Muse (the @shizi-shizi main agent), not by Antigravity.
