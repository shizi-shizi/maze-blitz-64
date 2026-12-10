import os

_TRANS = b"0" * 46 + b"1" + b"0" * 22 + b"1" + b"0" * 13 + b"1" + b"0" * 172


def _walk_forced(
    block: bytes, c: int, stride: int, dn_lim: int, cur: int, prev: int, target: int
) -> tuple[int, int]:
    """Collapse a forced degree-1 corridor, jumping straight runs with C bytes ops."""
    steps = 1
    if cur == target:
        return target, 1
    b_find = block.find
    b_rfind = block.rfind
    b_count = block.count
    tc = target % stride
    while True:
        diff = cur - prev
        if diff == 1:
            row_end = (cur // stride) * stride + c
            w = b_find(35, cur, row_end)
            end = row_end if w == -1 else w
            if cur < target < end:
                seg = target - cur
                if (cur < stride or b_count(35, cur - stride, target - stride) == seg) and (
                    cur >= dn_lim or b_count(35, cur + stride, target + stride) == seg
                ):
                    return target, steps + seg
            mid = end - 1 - cur
            if (
                mid >= 4
                and (cur < stride or b_count(35, cur - stride, end - 1 - stride) == mid)
                and (cur >= dn_lim or b_count(35, cur + stride, end - 1 + stride) == mid)
            ):
                steps += mid
                prev = end - 2
                cur = end - 1
        elif diff == -1:
            row_start = (cur // stride) * stride
            w = b_rfind(35, row_start, cur + 1)
            start = row_start if w == -1 else w + 1
            if start <= target < cur:
                seg = cur - target
                if (cur < stride or b_count(35, target + 1 - stride, cur + 1 - stride) == seg) and (
                    cur >= dn_lim or b_count(35, target + 1 + stride, cur + 1 + stride) == seg
                ):
                    return target, steps + seg
            mid = cur - start
            if (
                mid >= 4
                and (cur < stride or b_count(35, start + 1 - stride, cur + 1 - stride) == mid)
                and (cur >= dn_lim or b_count(35, start + 1 + stride, cur + 1 + stride) == mid)
            ):
                steps += mid
                prev = start + 1
                cur = start
        elif diff == stride:
            col = cur % stride
            cs = block[cur::stride]
            w = cs.find(35)
            rows = len(cs) if w == -1 else w
            if rows >= 5:
                if col == tc and cur < target < cur + rows * stride:
                    seg = (target - cur) // stride
                    if (
                        block[cur - 1 : target - 1 : stride].count(35) == seg
                        and block[cur + 1 : target + 1 : stride].count(35) == seg
                    ):
                        return target, steps + seg
                mid = rows - 1
                ev = cur + mid * stride
                if (
                    block[cur - 1 : ev - 1 : stride].count(35) == mid
                    and block[cur + 1 : ev + 1 : stride].count(35) == mid
                ):
                    steps += mid
                    prev = ev - stride
                    cur = ev
        elif diff == -stride:
            col = cur % stride
            cs = block[col : cur + 1 : stride]
            w = cs.rfind(35)
            rows = len(cs) if w == -1 else len(cs) - 1 - w
            if rows >= 5:
                sv = cur - (rows - 1) * stride
                if col == tc and sv <= target < cur:
                    seg = (cur - target) // stride
                    if (
                        block[target + stride - 1 : cur + stride - 1 : stride].count(35) == seg
                        and block[target + stride + 1 : cur + stride + 1 : stride].count(35) == seg
                    ):
                        return target, steps + seg
                mid = rows - 1
                if (
                    block[sv + stride - 1 : cur + stride - 1 : stride].count(35) == mid
                    and block[sv + stride + 1 : cur + stride + 1 : stride].count(35) == mid
                ):
                    steps += mid
                    prev = sv + stride
                    cur = sv

        nxt = -1
        cnt = 0
        for v in (cur - 1, cur + 1):
            if v != prev and block[v] > 35:
                if cnt:
                    return cur, steps
                nxt = v
                cnt = 1
        if cur >= stride:
            v = cur - stride
            if v != prev and block[v] > 35:
                if cnt:
                    return cur, steps
                nxt = v
                cnt = 1
        if cur < dn_lim:
            v = cur + stride
            if v != prev and block[v] > 35:
                if cnt:
                    return cur, steps
                nxt = v
                cnt = 1
        if cnt == 0:
            return -2, steps
        steps += 1
        if nxt == target:
            return target, steps
        prev = cur
        cur = nxt


def _lpath_clear(block: bytes, stride: int, sr: int, sc: int, er: int, ec: int, dr: int, dc: int) -> bool:
    r_lo, r_hi = (sr, er) if sr <= er else (er, sr)
    c_lo, c_hi = (sc, ec) if sc <= ec else (ec, sc)
    if (dc == 0 or block.find(35, sr * stride + c_lo, sr * stride + c_hi + 1) == -1) and (
        dr == 0 or 35 not in block[r_lo * stride + ec : r_hi * stride + ec + 1 : stride]
    ):
        return True
    if dr and dc:
        return (
            block.find(35, er * stride + c_lo, er * stride + c_hi + 1) == -1
            and 35 not in block[r_lo * stride + sc : r_hi * stride + sc + 1 : stride]
        )
    return False


def _solve_maze(block: bytes, c: int, stride: int, length: int) -> int:
    si = block.find(83)
    ei = block.find(69)
    sr, sc = divmod(si, stride)
    er, ec = divmod(ei, stride)
    dr = sr - er if sr >= er else er - sr
    dc = sc - ec if sc >= ec else ec - sc
    manh = dr + dc
    if manh == 1:
        return 1
    if _lpath_clear(block, stride, sr, sc, er, ec, dr, dc):
        return manh

    dn_lim = length - stride
    s_nxt = -1
    s_deg = 0
    if block[si - 1] > 35:
        s_nxt = si - 1; s_deg = 1
    if block[si + 1] > 35:
        s_nxt = si + 1; s_deg += 1
    if si >= stride and block[si - stride] > 35:
        s_nxt = si - stride; s_deg += 1
    if si < dn_lim and block[si + stride] > 35:
        s_nxt = si + stride; s_deg += 1
    if s_deg == 0:
        return -1

    e_nxt = -1
    e_deg = 0
    if block[ei - 1] > 35:
        e_nxt = ei - 1; e_deg = 1
    if block[ei + 1] > 35:
        e_nxt = ei + 1; e_deg += 1
    if ei >= stride and block[ei - stride] > 35:
        e_nxt = ei - stride; e_deg += 1
    if ei < dn_lim and block[ei + stride] > 35:
        e_nxt = ei + stride; e_deg += 1
    if e_deg == 0:
        return -1

    base_d = 0
    if s_deg == 1:
        si, ds_pre = _walk_forced(block, c, stride, dn_lim, s_nxt, si, ei)
        if si == ei:
            return ds_pre
        if si == -2:
            return -1
        base_d = ds_pre
    if e_deg == 1:
        ei, de_pre = _walk_forced(block, c, stride, dn_lim, e_nxt, ei, si)
        if ei == si:
            return base_d + de_pre
        if ei == -2:
            return -1
        base_d += de_pre

    if base_d:
        sr, sc = divmod(si, stride)
        er, ec = divmod(ei, stride)
        dr = sr - er if sr >= er else er - sr
        dc = sc - ec if sc >= ec else ec - sc
        manh = dr + dc
        if manh == 1:
            return base_d + 1
        if _lpath_clear(block, stride, sr, sc, er, ec, dr, dc):
            return base_d + manh

    if dr and dc and manh >= 12:
        step_r = stride if er > sr else -stride
        step_c = 1 if ec > sc else -1
        cur = si
        rc_rem, cc_rem = dr, dc
        while rc_rem or cc_rem:
            if rc_rem >= cc_rem and rc_rem and block[cur + step_r] > 35:
                cur += step_r; rc_rem -= 1
            elif cc_rem and block[cur + step_c] > 35:
                cur += step_c; cc_rem -= 1
            elif rc_rem and block[cur + step_r] > 35:
                cur += step_r; rc_rem -= 1
            else:
                break
        else:
            return base_d + manh

    parity_diff = manh & 1
    l1 = length - 1
    if si + ei < length:
        block = block[::-1]
        si = l1 - si
        ei = l1 - ei

    om = int(block.translate(_TRANS), 2)
    s1 = stride
    pad = 9 * s1
    margin = 8 * s1
    use_win = length > 17 * s1

    if use_win:
        b0 = l1 - si
        lo = 0 if b0 <= pad else b0 - pad
        hi = length if b0 + pad + 1 >= length else b0 + pad + 1
        oms = (om >> lo) & ((1 << (hi - lo)) - 1)
        fs, ps, ds, bs, es_end = 1 << (b0 - lo), 0, 0, lo, hi

        b1 = l1 - ei
        lo = 0 if b1 <= pad else b1 - pad
        hi = length if b1 + pad + 1 >= length else b1 + pad + 1
        ome = (om >> lo) & ((1 << (hi - lo)) - 1)
        fe, pe, de, be, ee_end = 1 << (b1 - lo), 0, 0, lo, hi
    else:
        fs, ps, ds, bs, oms, es_end = 1 << (l1 - si), 0, 0, 0, om, length
        fe, pe, de, be, ome, ee_end = 1 << (l1 - ei), 0, 0, 0, om, length

    while True:
        if fs.bit_count() > fe.bit_count():
            fs, ps, ds, bs, oms, es_end, fe, pe, de, be, ome, ee_end = (
                fe, pe, de, be, ome, ee_end, fs, ps, ds, bs, oms, es_end
            )

        if use_win and (es_end - bs < length):
            f_lo = bs + (fs & -fs).bit_length() - 1
            f_hi = bs + fs.bit_length()
            if (f_lo - margin < bs and bs > 0) or (f_hi + margin > es_end and es_end < length):
                n_bs = 0 if f_lo <= pad else f_lo - pad
                n_end = length if f_hi + pad >= length else f_hi + pad
                oms = (om >> n_bs) & ((1 << (n_end - n_bs)) - 1)
                if n_bs >= bs:
                    sh = n_bs - bs; fs >>= sh; ps >>= sh
                else:
                    sh = bs - n_bs; fs <<= sh; ps <<= sh
                bs = n_bs; es_end = n_end

        nf = ((fs << 1) | (fs >> 1) | (fs << s1) | (fs >> s1)) & oms
        f1 = (nf | ps) ^ ps
        nf = ((f1 << 1) | (f1 >> 1) | (f1 << s1) | (f1 >> s1)) & oms
        f2 = (nf | fs) ^ fs
        nf = ((f2 << 1) | (f2 >> 1) | (f2 << s1) | (f2 >> s1)) & oms
        f3 = (nf | f1) ^ f1
        nf = ((f3 << 1) | (f3 >> 1) | (f3 << s1) | (f3 >> s1)) & oms
        f4 = (nf | f2) ^ f2
        nf = ((f4 << 1) | (f4 >> 1) | (f4 << s1) | (f4 >> s1)) & oms
        f5 = (nf | f3) ^ f3
        nf = ((f5 << 1) | (f5 >> 1) | (f5 << s1) | (f5 >> s1)) & oms
        f6 = (nf | f4) ^ f4
        nf = ((f6 << 1) | (f6 >> 1) | (f6 << s1) | (f6 >> s1)) & oms
        f7 = (nf | f5) ^ f5
        nf = ((f7 << 1) | (f7 >> 1) | (f7 << s1) | (f7 >> s1)) & oms
        f8 = (nf | f6) ^ f6

        if bs < be + fe.bit_length() and be < es_end:
            fe_rel = (fe << (be - bs)) if be >= bs else (fe >> (bs - be))
            if (ds + 1 + de) & 1 == parity_diff:
                if (f1 | f3 | f5 | f7) & fe_rel:
                    if f1 & fe_rel: return base_d + ds + 1 + de
                    if f3 & fe_rel: return base_d + ds + 3 + de
                    if f5 & fe_rel: return base_d + ds + 5 + de
                    return base_d + ds + 7 + de
            elif (f2 | f4 | f6 | f8) & fe_rel:
                if f2 & fe_rel: return base_d + ds + 2 + de
                if f4 & fe_rel: return base_d + ds + 4 + de
                if f6 & fe_rel: return base_d + ds + 6 + de
                return base_d + ds + 8 + de

        if not f8:
            return -1
        ps = f7
        fs = f8
        ds += 8


def solve_bytes(data: bytes) -> bytes:
    if not data.endswith(b"\n"):
        data += b"\n"
    find = data.find
    p = find(10)
    t = int(data[:p])
    p += 1
    out = []
    append = out.append
    solve = _solve_maze
    for _ in range(t):
        nl = find(10, p)
        sp = find(32, p, nl)
        r = int(data[p:sp])
        c = int(data[sp + 1 : nl])
        p = nl + 1
        stride = c + 1
        length = r * stride
        append(str(solve(data[p : p + length], c, stride, length)))
        p += length
    return ("\n".join(out) + "\n").encode("ascii")


def main() -> None:
    env = os.environ
    in_dir = env.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = env.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    ifd = os.open(in_dir + "/" + name, os.O_RDONLY)
    chunks = []
    while True:
        chunk = os.read(ifd, 1 << 20)
        if not chunk:
            break
        chunks.append(chunk)
    os.close(ifd)
    res = solve_bytes(chunks[0] if len(chunks) == 1 else b"".join(chunks))

    stem = name[:-3] if name.endswith(".in") else name
    ofd = os.open(out_dir + "/" + stem + ".out", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    view = memoryview(res)
    sent = 0
    total = len(res)
    while sent < total:
        sent += os.write(ofd, view[sent:])
    os.close(ofd)


if __name__ == "__main__":
    main()
    os._exit(0)
