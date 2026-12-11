import os

_T = b"0" * 46 + b"1" + b"0" * 22 + b"1" + b"0" * 13 + b"1" + b"0" * 172
_t2 = None


def _load_t2():
    global _t2
    fd = os.open(__file__[:-7] + "corr.py", os.O_RDONLY)
    chunks = []
    while True:
        ch = os.read(fd, 65536)
        if not ch:
            break
        chunks.append(ch)
    os.close(fd)
    ns = {}
    exec(b"".join(chunks), ns)
    _t2 = ns["solve_t2"]
    return _t2


def _solve(b, r, c, w, n):
    si, ei = b.find(83), b.find(69)
    sr, sc = divmod(si, w)
    er, ec = divmod(ei, w)
    dr = sr - er if sr >= er else er - sr
    dc = sc - ec if sc >= ec else ec - sc
    manh = dr + dc
    if manh == 1:
        return 1
    r0, r1 = (sr, er) if sr <= er else (er, sr)
    c0, c1 = (sc, ec) if sc <= ec else (ec, sc)
    if (not dc or b.find(35, sr * w + c0, sr * w + c1 + 1) < 0) and (
        not dr or 35 not in b[r0 * w + ec : r1 * w + ec + 1 : w]
    ):
        return manh
    if dr and dc and b.find(35, er * w + c0, er * w + c1 + 1) < 0 and 35 not in b[r0 * w + sc : r1 * w + sc + 1 : w]:
        return manh
    if dr and dc and manh >= 10:
        sr_s = w if er > sr else -w
        sc_s = 1 if ec > sc else -1
        for u, rs, cs in ((si, sr_s, sc_s), (ei, -sr_s, -sc_s)):
            rr, cc = dr, dc
            while rr or cc:
                if rr >= cc and b[u + rs] > 35:
                    u += rs
                    rr -= 1
                elif cc and b[u + cs] > 35:
                    u += cs
                    cc -= 1
                elif rr and b[u + rs] > 35:
                    u += rs
                    rr -= 1
                else:
                    break
            else:
                return manh
    if _t2 is not None and n > 800:
        return _t2(b, r, c, w, n, si, ei)
    ob, osi, oei = b, si, ei
    n1 = n - 1
    if si + ei < n:
        b = b[::-1]
        si = n1 - si
        ei = n1 - ei
    m = int(b.translate(_T), 2)
    fs, ps, ds = 1 << (n1 - si), 0, 0
    fe, pe, de = 1 << (n1 - ei), 0, 0
    pd = manh & 1
    it = 0
    while True:
        it += 1
        if it == 2 or (it > 2 and fs.bit_length() > fe.bit_length()):
            fs, ps, ds, fe, pe, de = fe, pe, de, fs, ps, ds
        f1 = ((fs << 1) | (fs >> 1) | (fs << w) | (fs >> w)) & (m ^ ps)
        f2 = ((f1 << 1) | (f1 >> 1) | (f1 << w) | (f1 >> w)) & (m ^ fs)
        f3 = ((f2 << 1) | (f2 >> 1) | (f2 << w) | (f2 >> w)) & (m ^ f1)
        f4 = ((f3 << 1) | (f3 >> 1) | (f3 << w) | (f3 >> w)) & (m ^ f2)
        f5 = ((f4 << 1) | (f4 >> 1) | (f4 << w) | (f4 >> w)) & (m ^ f3)
        f6 = ((f5 << 1) | (f5 >> 1) | (f5 << w) | (f5 >> w)) & (m ^ f4)
        f7 = ((f6 << 1) | (f6 >> 1) | (f6 << w) | (f6 >> w)) & (m ^ f5)
        f8 = ((f7 << 1) | (f7 >> 1) | (f7 << w) | (f7 >> w)) & (m ^ f6)
        if (ds + 1 + de) & 1 == pd:
            if (f1 | f3 | f5 | f7) & fe:
                return ds + de + (1 if f1 & fe else 3 if f3 & fe else 5 if f5 & fe else 7)
        elif (f2 | f4 | f6 | f8) & fe:
            return ds + de + (2 if f2 & fe else 4 if f4 & fe else 6 if f6 & fe else 8)
        if not f8:
            return -1
        ps, fs, ds = f7, f8, ds + 8
        if it == 4 and n > 1500 and fs.bit_count() <= 4 and fe.bit_count() <= 4:
            return (_t2 or _load_t2())(ob, r, c, w, n, osi, oei)


def solve_bytes(data):
    if not data.endswith(b"\n"):
        data += b"\n"
    find = data.find
    p = find(10)
    t = int(data[:p])
    p += 1
    out = []
    app = out.append
    solve = _solve
    for _ in range(t):
        nl = find(10, p)
        sp = find(32, p, nl)
        r = int(data[p:sp])
        c = int(data[sp + 1 : nl])
        p = nl + 1
        w = c + 1
        n = r * w
        app(str(solve(data[p : p + n], r, c, w, n)))
        p += n
    return ("\n".join(out) + "\n").encode("ascii")


def main():
    env = os.environ
    in_dir = env.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = env.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    ifd = os.open(in_dir + "/" + name, os.O_RDONLY)
    chunks = []
    while True:
        ch = os.read(ifd, 1 << 20)
        if not ch:
            break
        chunks.append(ch)
    os.close(ifd)
    res = solve_bytes(chunks[0] if len(chunks) == 1 else b"".join(chunks))
    stem = name[:-3] if name.endswith(".in") else name
    ofd = os.open(out_dir + "/" + stem + ".out", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    view = memoryview(res)
    sent, total = 0, len(res)
    while sent < total:
        sent += os.write(ofd, view[sent:])
    os.close(ofd)


if __name__ == "__main__":
    main()
    os._exit(0)
