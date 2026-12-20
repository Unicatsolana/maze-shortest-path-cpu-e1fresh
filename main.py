import os

# Maze shortest path, least CPU.
# Three routes per maze, cheapest first:
# 1. Monotone check: a path using only moves that shrink the Manhattan
#    distance to E has length == Manhattan distance, the lower bound.
#    Row-by-row bitset DP finds whether such a path exists in
#    O(rows) bigint ops. Open grids, lattices and sparse random walls
#    usually have one, so they never reach a search.
# 2. Bitset bidirectional BFS: one bigint dilation per level. Wins
#    when the frontier spans the grid and the answer is short
#    relative to the cell count. Aborts to route 3 if the frontier
#    stays narrow (corridors), where dilation pays full-grid cost
#    for a handful of cells.
# 3. Cell bidirectional BFS over a list-of-ints grid where open cells
#    are 0, so the hot test is `if not v`. Expands the smaller
#    frontier one level at a time; first contact between the two
#    visited balls is optimal because the contacted cell must lie on
#    the other ball's boundary (an interior cell would have pulled
#    the contacting cell into that ball earlier).

TAB_BITS = bytes.maketrans(b"#.\nSE", b"01011")
TAB_ZERO = bytes.maketrans(b".SE", b"\x00\x00\x00")


def monotone(rows, sr, sc, er, ec):
    """True if a Manhattan-length path exists, False if not,
    None if the iteration budget ran out (caller falls through)."""
    dr = 1 if er >= sr else -1
    dc = 1 if ec >= sc else -1
    c1, c2 = (sc, ec) if dc > 0 else (ec, sc)
    width = c2 - c1 + 1
    budget = 10 * (abs(er - sr) + width) + 64
    reach = 0
    iters = 0
    r = sr
    while True:
        row = rows[r][c1:c2 + 1]
        if dc < 0:
            row = row[::-1]
        open_bits = int(row.translate(TAB_BITS), 2)
        if r == sr:
            reach = 1 << (width - 1)
        else:
            reach &= open_bits
            if not reach:
                return False
        while True:
            iters += 1
            if iters > budget:
                return None
            new = reach | ((reach >> 1) & open_bits)
            if new == reach:
                break
            reach = new
        if r == er:
            return bool(reach & 1)
        r += dr


def bit_bfs(m, w, s, e, manhattan):
    """Bidirectional bitset BFS. Returns the answer, or None to
    abort to the cell search when the frontier stays narrow."""
    body = m if m.endswith(b"\n") else m + b"\n"
    text = b"0" * w + body.translate(TAB_BITS) + b"0" * w
    length = len(text)
    mask = int(text, 2)
    fa = 1 << (length - 1 - (s + w))
    fb = 1 << (length - 1 - (e + w))
    va = fa
    vb = fb
    pa = 1
    pb = 1
    da = 0
    db = 0
    levels = 0
    narrow = length // 1200
    level_cap = manhattan * 3 + 128
    while fa and fb:
        levels += 1
        if levels > level_cap:
            return None
        if levels > 48 and levels % 16 == 0 and pa + pb < narrow:
            return None
        if pa <= pb:
            cand = ((fa << 1) | (fa >> 1) | (fa << w) | (fa >> w)) & mask
            if cand & vb:
                return da + db + 1
            fa = cand & ~va
            va |= fa
            da += 1
            pa = fa.bit_count()
        else:
            cand = ((fb << 1) | (fb >> 1) | (fb << w) | (fb >> w)) & mask
            if cand & va:
                return da + db + 1
            fb = cand & ~vb
            vb |= fb
            db += 1
            pb = fb.bit_count()
    return -1


def cell_bfs(m, w, s, e):
    raw = b"#" * w + m + (b"" if m.endswith(b"\n") else b"\n") + b"#" * w
    g = list(raw.translate(TAB_ZERO))
    s += w
    e += w
    g[s] = 1
    g[e] = 2
    fa = [s]
    fb = [e]
    da = 0
    db = 0
    while fa and fb:
        if len(fa) <= len(fb):
            nxt = []
            ap = nxt.append
            for p in fa:
                q = p - 1
                v = g[q]
                if not v:
                    g[q] = 1
                    ap(q)
                elif v == 2:
                    return da + db + 1
                q = p + 1
                v = g[q]
                if not v:
                    g[q] = 1
                    ap(q)
                elif v == 2:
                    return da + db + 1
                q = p - w
                v = g[q]
                if not v:
                    g[q] = 1
                    ap(q)
                elif v == 2:
                    return da + db + 1
                q = p + w
                v = g[q]
                if not v:
                    g[q] = 1
                    ap(q)
                elif v == 2:
                    return da + db + 1
            fa = nxt
            da += 1
        else:
            nxt = []
            ap = nxt.append
            for p in fb:
                q = p - 1
                v = g[q]
                if not v:
                    g[q] = 2
                    ap(q)
                elif v == 1:
                    return da + db + 1
                q = p + 1
                v = g[q]
                if not v:
                    g[q] = 2
                    ap(q)
                elif v == 1:
                    return da + db + 1
                q = p - w
                v = g[q]
                if not v:
                    g[q] = 2
                    ap(q)
                elif v == 1:
                    return da + db + 1
                q = p + w
                v = g[q]
                if not v:
                    g[q] = 2
                    ap(q)
                elif v == 1:
                    return da + db + 1
            fb = nxt
            db += 1
    return -1


def solve(m):
    c = m.find(b"\n")
    if c < 0:
        c = len(m)
    w = c + 1
    s = m.find(83)
    e = m.find(69)
    sr, sc = divmod(s, w)
    er, ec = divmod(e, w)
    manhattan = abs(er - sr) + abs(ec - sc)
    if manhattan == 1:
        return 1
    rows_count = m.count(b"\n") + 1
    if rows_count == 1 or c == 1:
        lo, hi = (s, e) if s < e else (e, s)
        return -1 if b"#" in m[lo:hi] else manhattan
    rect = (abs(er - sr) + 1) * (abs(ec - sc) + 1)
    if rect >= 2000:
        rows = m.split(b"\n")
        if monotone(rows, sr, sc, er, ec):
            return manhattan
    cells = rows_count * c
    if cells >= 20000:
        walls = m.count(35)
        open_cells = cells - walls
        # Bitset dilation costs ~answer * cells word-ops; the cell
        # search costs ~open cells of Python work. Dilation only
        # pays on sparse walls with a short answer relative to size.
        if walls * 5 <= cells and manhattan * cells < open_cells * 1000:
            ans = bit_bfs(m, w, s, e, manhattan)
            if ans is not None:
                return ans
    return cell_bfs(m, w, s, e)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = [n for n in os.listdir(in_dir) if n.endswith(".in")][0]
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    if data.endswith(b"\n"):
        data = data[:-1]
    answers = [str(solve(m)) for m in data.split(b"\n\n")]
    os.makedirs(out_dir, exist_ok=True)
    out_name = name[:-3] + ".out"
    with open(os.path.join(out_dir, out_name), "w") as f:
        f.write("\n".join(answers) + "\n")



if __name__ == "__main__":
    main()
