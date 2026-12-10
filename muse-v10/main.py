"""64-Maze Blitz: hybrid solver (v10).

Same I/O contract as v2/v6/v8.  Dispatch per maze:
- large AND corridor-like grids (R*C >= 8000 and open ratio < 0.7):
  bipartite half-size bitboard BFS (v8).  On the practice set v8 wins
  on the biggest/longest mazes, where the smaller ints outweigh its
  heavier build.
- otherwise: whole-grid single-int bitset BFS (v2/v6).

Both solvers are exact; the dispatch only picks which exact solver runs.
"""

import os
import sys

_TRANS01 = bytes.maketrans(b".#SE", b"1011")


def solve_bitset(lines, r0, R, C):
    """Whole-grid single-int bitset BFS (v2/v6)."""
    W = C + 2
    open_mask = 0
    start_bit = 0
    target_bit = 0
    for r in range(R):
        row = lines[r0 + r]
        m = int(row.translate(_TRANS01), 2)
        open_mask |= m << ((r + 1) * W + 1)
        si = row.find(b"S")
        if si >= 0:
            start_bit = 1 << ((r + 1) * W + 1 + (C - 1 - si))
        ei = row.find(b"E")
        if ei >= 0:
            target_bit = 1 << ((r + 1) * W + 1 + (C - 1 - ei))
    frontier = start_bit
    visited = start_bit
    dist = 0
    om = open_mask
    tb = target_bit
    w = W
    while frontier:
        dist += 1
        nxt = ((frontier << 1) | (frontier >> 1)
               | (frontier << w) | (frontier >> w)) & om & ~visited
        if nxt & tb:
            return dist
        if nxt == 0:
            return -1
        visited |= nxt
        frontier = nxt
    return -1


def solve_bipartite(lines, r0, R, C):
    """Bipartite half-size bitboard BFS (v8)."""
    Cp = C if C % 2 == 0 else C + 1
    H = Cp // 2
    B_open = 0
    W_open = 0
    s_bit = 0
    s_is_black = True
    t_bit = 0
    t_is_black = True
    for r in range(R):
        row = lines[r0 + r]
        rp = r % 2
        base = r * H
        black = row[rp::2][::-1].translate(_TRANS01)
        white = row[1 - rp::2][::-1].translate(_TRANS01)
        B_open |= int(black, 2) << base
        W_open |= int(white, 2) << base
        si = row.find(b"S")
        if si >= 0:
            if (r + si) % 2 == 0:
                s_bit = 1 << (base + (si - rp) // 2)
                s_is_black = True
            else:
                s_bit = 1 << (base + (si - (1 - rp)) // 2)
                s_is_black = False
        ei = row.find(b"E")
        if ei >= 0:
            if (r + ei) % 2 == 0:
                t_bit = 1 << (base + (ei - rp) // 2)
                t_is_black = True
            else:
                t_bit = 1 << (base + (ei - (1 - rp)) // 2)
                t_is_black = False
    even_mask = 0
    odd_mask = 0
    row_starts = 0
    row_ends = 0
    rowbits = (1 << H) - 1
    for r in range(R):
        m = rowbits << (r * H)
        if r % 2 == 0:
            even_mask |= m
        else:
            odd_mask |= m
        row_starts |= 1 << (r * H)
        row_ends |= 1 << ((r + 1) * H - 1)
    even_no_start = even_mask & ~row_starts
    odd_no_end = odd_mask & ~row_ends
    odd_no_start = odd_mask & ~row_starts
    even_no_end = even_mask & ~row_ends
    if s_is_black:
        Bf, Bv = s_bit, s_bit
        Wf, Wv = 0, 0
        cur_black = True
    else:
        Wf, Wv = s_bit, s_bit
        Bf, Bv = 0, 0
        cur_black = False
    dist = 0
    tb = t_bit
    while True:
        dist += 1
        if cur_black:
            left = ((Bf & even_no_start) >> 1) | (Bf & odd_mask)
            right = (Bf & even_mask) | ((Bf & odd_no_end) << 1)
            up = Bf >> H
            down = Bf << H
            nxt = (left | right | up | down) & W_open & ~Wv
            if nxt == 0:
                return -1
            if (not t_is_black) and (nxt & tb):
                return dist
            Wv |= nxt
            Wf = nxt
            cur_black = False
        else:
            left = (Wf & even_mask) | ((Wf & odd_no_start) >> 1)
            right = ((Wf & even_no_end) << 1) | (Wf & odd_mask)
            up = Wf >> H
            down = Wf << H
            nxt = (left | right | up | down) & B_open & ~Bv
            if nxt == 0:
                return -1
            if t_is_black and (nxt & tb):
                return dist
            Bv |= nxt
            Bf = nxt
            cur_black = True


def solve_maze(lines, r0, R, C):
    # v10 refined split: bipartite only for large, low-open-ratio mazes
    # (the final's long snake/weave corridors: open ratio ~0.5, answers
    # 1000s of steps, where v8's half-size ints win per BFS layer).
    # Everything else keeps v2/v6 bitset, so the practice set runs at v6
    # speed.  Open count is bytes.count (C speed), ~us per maze.
    if R * C >= 8000:
        open_n = 0
        for r in range(R):
            row = lines[r0 + r]
            open_n += row.count(b".") + row.count(b"S") + row.count(b"E")
        if open_n * 10 < R * C * 7:  # open ratio < 0.7
            return solve_bipartite(lines, r0, R, C)
    return solve_bitset(lines, r0, R, C)


def main():
    in_path = None
    out_path = None
    if len(sys.argv) > 1:
        in_path = sys.argv[1]
        if len(sys.argv) > 2:
            out_path = sys.argv[2]
    else:
        try:
            names = os.listdir("/input")
        except OSError:
            names = []
        for name in names:
            if name.endswith(".in"):
                in_path = os.path.join("/input", name)
                out_path = os.path.join("/output", name[:-3] + ".out")
                break
    if in_path is None:
        data = sys.stdin.buffer.read().splitlines()
        out = sys.stdout
    else:
        with open(in_path, "rb") as f:
            data = f.read().splitlines()
        out = None
    idx = 0
    t = int(data[idx])
    idx += 1
    answers = []
    for _ in range(t):
        parts = data[idx].split()
        idx += 1
        R = int(parts[0])
        C = int(parts[1])
        answers.append(str(solve_maze(data, idx, R, C)))
        idx += R
    text = "\n".join(answers) + "\n"
    if out is not None:
        out.write(text)
    else:
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        with open(out_path, "w") as f:
            f.write(text)


if __name__ == "__main__":
    main()
