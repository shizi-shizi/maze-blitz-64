_T = b"0" * 46 + b"1" + b"0" * 22 + b"1" + b"0" * 13 + b"1" + b"0" * 172


def _walk(b, c, w, dn, u, p, tgt):
    """Collapse a forced degree-1 corridor with C horizontal and vertical run jumps."""
    k = 1
    if u == tgt:
        return tgt, 1
    bf, br, bc = b.find, b.rfind, b.count
    tc = tgt % w
    while True:
        d = u - p
        if d == 1:
            e = (u // w) * w + c
            x = bf(35, u, e)
            if x >= 0:
                e = x
            if u < tgt < e:
                s = tgt - u
                if (u < w or bc(35, u - w, tgt - w) == s) and (u >= dn or bc(35, u + w, tgt + w) == s):
                    return tgt, k + s
            m = e - 1 - u
            if m >= 4 and (u < w or bc(35, u - w, e - 1 - w) == m) and (u >= dn or bc(35, u + w, e - 1 + w) == m):
                k += m
                p = e - 2
                u = e - 1
        elif d == -1:
            a = (u // w) * w
            x = br(35, a, u + 1)
            if x >= 0:
                a = x + 1
            if a <= tgt < u:
                s = u - tgt
                if (u < w or bc(35, tgt + 1 - w, u + 1 - w) == s) and (u >= dn or bc(35, tgt + 1 + w, u + 1 + w) == s):
                    return tgt, k + s
            m = u - a
            if m >= 4 and (u < w or bc(35, a + 1 - w, u + 1 - w) == m) and (u >= dn or bc(35, a + 1 + w, u + 1 + w) == m):
                k += m
                p = a + 1
                u = a
        elif d == w:
            col = u % w
            cs = b[u::w]
            x = cs.find(35)
            rows = len(cs) if x < 0 else x
            if rows >= 5:
                if col == tc and u < tgt < u + rows * w:
                    s = (tgt - u) // w
                    if b[u - 1 : tgt - 1 : w].count(35) == s and b[u + 1 : tgt + 1 : w].count(35) == s:
                        return tgt, k + s
                m = rows - 1
                ev = u + m * w
                if b[u - 1 : ev - 1 : w].count(35) == m and b[u + 1 : ev + 1 : w].count(35) == m:
                    k += m
                    p = ev - w
                    u = ev
        elif d == -w:
            col = u % w
            cs = b[col : u + 1 : w]
            x = cs.rfind(35)
            rows = len(cs) if x < 0 else len(cs) - 1 - x
            if rows >= 5:
                sv = u - (rows - 1) * w
                if col == tc and sv <= tgt < u:
                    s = (u - tgt) // w
                    if b[tgt + w - 1 : u + w - 1 : w].count(35) == s and b[tgt + w + 1 : u + w + 1 : w].count(35) == s:
                        return tgt, k + s
                m = rows - 1
                if b[sv + w - 1 : u + w - 1 : w].count(35) == m and b[sv + w + 1 : u + w + 1 : w].count(35) == m:
                    k += m
                    p = sv + w
                    u = sv

        nx = -1
        q = 0
        for v in (u - 1, u + 1, u - w if u >= w else -1, u + w if u < dn else -1):
            if v >= 0 and v != p and b[v] > 35:
                if q:
                    return u, k
                nx = v
                q = 1
        if not q:
            return -2, k
        k += 1
        if nx == tgt:
            return tgt, k
        p = u
        u = nx


def solve_t2(b, c, w, n, si, ei, manh):
    dn = n - w
    sn = en = -1
    sd = ed = 0
    for v in (si - 1, si + 1, si - w if si >= w else -1, si + w if si < dn else -1):
        if v >= 0 and b[v] > 35:
            sn = v
            sd += 1
    if not sd:
        return -1
    for v in (ei - 1, ei + 1, ei - w if ei >= w else -1, ei + w if ei < dn else -1):
        if v >= 0 and b[v] > 35:
            en = v
            ed += 1
    if not ed:
        return -1

    base = 0
    if sd == 1:
        si, dp = _walk(b, c, w, dn, sn, si, ei)
        if si == ei:
            return dp
        if si == -2:
            return -1
        base = dp
    if ed == 1:
        ei, dp = _walk(b, c, w, dn, en, ei, si)
        if ei == si:
            return base + dp
        if ei == -2:
            return -1
        base += dp

    if base:
        sr, sc = divmod(si, w)
        er, ec = divmod(ei, w)
        dr = sr - er if sr >= er else er - sr
        dc = sc - ec if sc >= ec else ec - sc
        manh = dr + dc
        if manh == 1:
            return base + 1
        r0, r1 = (sr, er) if sr <= er else (er, sr)
        c0, c1 = (sc, ec) if sc <= ec else (ec, sc)
        if (not dc or b.find(35, sr * w + c0, sr * w + c1 + 1) < 0) and (
            not dr or 35 not in b[r0 * w + ec : r1 * w + ec + 1 : w]
        ):
            return base + manh
        if dr and dc and b.find(35, er * w + c0, er * w + c1 + 1) < 0 and 35 not in b[r0 * w + sc : r1 * w + sc + 1 : w]:
            return base + manh

    pd = manh & 1
    n1 = n - 1
    if si + ei < n:
        b = b[::-1]
        si = n1 - si
        ei = n1 - ei

    om = int(b.translate(_T), 2)
    pad = 9 * w
    mar = 8 * w
    shr = 18 * w
    uwin = n > 17 * w

    if uwin:
        b0 = n1 - si
        lo = 0 if b0 <= pad else b0 - pad
        hi = n if b0 + pad + 1 >= n else b0 + pad + 1
        ms = (om >> lo) & ((1 << (hi - lo)) - 1)
        fs, ps, ds, bs, es = 1 << (b0 - lo), 0, 0, lo, hi

        b1 = n1 - ei
        lo = 0 if b1 <= pad else b1 - pad
        hi = n if b1 + pad + 1 >= n else b1 + pad + 1
        me = (om >> lo) & ((1 << (hi - lo)) - 1)
        fe, pe, de, be, ee = 1 << (b1 - lo), 0, 0, lo, hi
    else:
        fs, ps, ds, bs, ms, es = 1 << (n1 - si), 0, 0, 0, om, n
        fe, pe, de, be, me, ee = 1 << (n1 - ei), 0, 0, 0, om, n

    it = 0
    while True:
        it += 1
        if it == 2 or (it > 2 and fs.bit_length() > fe.bit_length()):
            fs, ps, ds, bs, ms, es, fe, pe, de, be, me, ee = fe, pe, de, be, me, ee, fs, ps, ds, bs, ms, es

        if uwin and (es - bs < n or bs > 0):
            fh = fs.bit_length()
            fl = (fs & -fs).bit_length() - 1
            if (fl < mar and bs > 0) or (bs + fh + mar > es and es < n) or fl > shr or es - bs - fh > shr:
                alo = bs + fl
                nb = 0 if alo <= pad else alo - pad
                ne = n if bs + fh + pad >= n else bs + fh + pad
                if nb != bs or ne != es:
                    ms = (om >> nb) & ((1 << (ne - nb)) - 1)
                    if nb >= bs:
                        sh = nb - bs
                        fs >>= sh
                        ps >>= sh
                    else:
                        sh = bs - nb
                        fs <<= sh
                        ps <<= sh
                    ps &= ms
                    bs, es = nb, ne

        f1 = ((fs << 1) | (fs >> 1) | (fs << w) | (fs >> w)) & (ms ^ ps)
        f2 = ((f1 << 1) | (f1 >> 1) | (f1 << w) | (f1 >> w)) & (ms ^ fs)
        f3 = ((f2 << 1) | (f2 >> 1) | (f2 << w) | (f2 >> w)) & (ms ^ f1)
        f4 = ((f3 << 1) | (f3 >> 1) | (f3 << w) | (f3 >> w)) & (ms ^ f2)
        f5 = ((f4 << 1) | (f4 >> 1) | (f4 << w) | (f4 >> w)) & (ms ^ f3)
        f6 = ((f5 << 1) | (f5 >> 1) | (f5 << w) | (f5 >> w)) & (ms ^ f4)
        f7 = ((f6 << 1) | (f6 >> 1) | (f6 << w) | (f6 >> w)) & (ms ^ f5)
        f8 = ((f7 << 1) | (f7 >> 1) | (f7 << w) | (f7 >> w)) & (ms ^ f6)

        if bs < be + fe.bit_length() and be < es:
            fr = fe << (be - bs) if be >= bs else fe >> (bs - be)
            if (ds + 1 + de) & 1 == pd:
                if (f1 | f3 | f5 | f7) & fr:
                    return base + ds + de + (1 if f1 & fr else 3 if f3 & fr else 5 if f5 & fr else 7)
            elif (f2 | f4 | f6 | f8) & fr:
                return base + ds + de + (2 if f2 & fr else 4 if f4 & fr else 6 if f6 & fr else 8)

        if not f8:
            return -1
        ps, fs, ds = f7, f8, ds + 8
