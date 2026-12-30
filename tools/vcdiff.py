"""Minimal VCDIFF (RFC 3284) encoder/decoder, compatible with xdelta3 (no secondary compression).

python tools/vcdiff.py encode <source> <target> <patch.xdelta>
python tools/vcdiff.py decode <source> <patch.xdelta> <out>

Encoding: windows of up to 4 MB of target, each with the whole source file as its source
segment; greedy block matching (16-byte blocks hashed from the source) -> COPY / ADD with the
default code table (single instructions with explicit sizes, VCD_SELF addressing).
"""
import sys

WIN = 1 << 22
BLK = 16


def put_int(n):
    """RFC 3284 base-128 big-endian varint."""
    out = [n & 0x7F]
    n >>= 7
    while n:
        out.append((n & 0x7F) | 0x80)
        n >>= 7
    return bytes(reversed(out))


def get_int(b, i):
    n = 0
    while True:
        c = b[i]
        i += 1
        n = (n << 7) | (c & 0x7F)
        if not c & 0x80:
            return n, i


def build_index(src):
    idx = {}
    for o in range(0, len(src) - BLK + 1, BLK):
        idx.setdefault(src[o:o + BLK], o)
    return idx


def encode_window(src, idx, tgt):
    data = bytearray()   # ADD data
    inst = bytearray()   # instructions
    addr = bytearray()   # COPY addresses
    i = 0
    pend = bytearray()

    def flush_add():
        if pend:
            inst.append(1)                 # ADD, size 0 -> explicit size
            inst.extend(put_int(len(pend)))
            data.extend(pend)
            pend.clear()

    n = len(tgt)
    while i < n:
        m = None
        if i + BLK <= n:
            s = idx.get(bytes(tgt[i:i + BLK]))
            if s is not None:
                # extend forward
                ln = BLK
                while i + ln < n and s + ln < len(src) and src[s + ln] == tgt[i + ln]:
                    ln += 1
                # extend backward into pending adds
                back = 0
                while back < len(pend) and s - back - 1 >= 0 and src[s - back - 1] == pend[-1 - back]:
                    back += 1
                m = (s - back, ln + back, back)
        if m and m[1] >= 24:
            s, ln, back = m
            if back:
                del pend[len(pend) - back:]
            flush_add()
            inst.append(19)                    # COPY mode 0 (SELF), size 0 -> explicit
            inst.extend(put_int(ln))
            addr.extend(put_int(s))
            i += ln - back
        else:
            pend.append(tgt[i])
            i += 1
    flush_add()
    body = put_int(len(tgt)) + b'\x00' + put_int(len(data)) + put_int(len(inst)) + put_int(len(addr))
    body += bytes(data) + bytes(inst) + bytes(addr)
    win = bytes([0x01]) + put_int(len(src)) + put_int(0)   # VCD_SOURCE, whole source
    win += put_int(len(body)) + body
    return win


def encode(src, tgt):
    out = bytearray(b'\xD6\xC3\xC4\x00')   # 'VCD' + version 0
    out.append(0)                            # hdr_indicator: no secondary, no custom table
    idx = build_index(src)
    for w in range(0, max(len(tgt), 1), WIN):
        out += encode_window(src, idx, tgt[w:w + WIN])
    return bytes(out)


def decode(src, patch):
    assert patch[:4] == b'\xD6\xC3\xC4\x00'
    i = 5
    if patch[4] & 1:
        raise ValueError('secondary compression not supported')
    out = bytearray()
    while i < len(patch):
        ind = patch[i]
        i += 1
        seg_len = seg_pos = 0
        if ind & 3:
            seg_len, i = get_int(patch, i)
            seg_pos, i = get_int(patch, i)
        dlen, i = get_int(patch, i)
        start = i
        tlen, i = get_int(patch, i)
        i += 1  # delta indicator
        ld, i = get_int(patch, i)
        li, i = get_int(patch, i)
        la, i = get_int(patch, i)
        data = patch[i:i + ld]
        i += ld
        inst = patch[i:i + li]
        i += li
        adr = patch[i:i + la]
        i += la
        seg = src[seg_pos:seg_pos + seg_len] if ind & 1 else bytes(out[seg_pos:seg_pos + seg_len])
        win = bytearray()
        di = ii = ai = 0
        while ii < len(inst):
            op = inst[ii]
            ii += 1
            size, ii = get_int(inst, ii)
            if op == 1:
                win += data[di:di + size]
                di += size
            elif op == 19:
                a, ai = get_int(adr, ai)
                for k in range(size):
                    pos = a + k
                    win.append(seg[pos] if pos < len(seg) else win[pos - len(seg)])
            else:
                raise ValueError('opcode %d not supported by this minimal decoder' % op)
        assert len(win) == tlen, (len(win), tlen)
        out += win
        assert i == start + dlen
    return bytes(out)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'encode':
        s = open(sys.argv[2], 'rb').read()
        t = open(sys.argv[3], 'rb').read()
        p = encode(s, t)
        open(sys.argv[4], 'wb').write(p)
        assert decode(s, p) == t
        print('patch', len(p), 'bytes (verified)')
    else:
        s = open(sys.argv[2], 'rb').read()
        open(sys.argv[4], 'wb').write(decode(s, open(sys.argv[3], 'rb').read()))
