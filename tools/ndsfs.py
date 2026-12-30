"""Minimal NDS ROM filesystem reader / rebuilder.

Usage:
  python tools/ndsfs.py extract <rom.nds> <outdir>
  python tools/ndsfs.py list <rom.nds>

Library:
  rom = NDSRom.load(path); rom.files -> {path: bytes}; rom.arm9, rom.overlays9 ...
  rom.replace(path, data); rom.save(out_path)
"""
import os
import struct
import sys


def u16(b, o):
    return struct.unpack_from('<H', b, o)[0]


def u32(b, o):
    return struct.unpack_from('<I', b, o)[0]


def crc16(data, crc=0xFFFF):
    for byte in data:
        crc ^= byte
        for _ in range(8):
            if crc & 1:
                crc = (crc >> 1) ^ 0xA001
            else:
                crc >>= 1
    return crc


class NDSRom:
    def __init__(self, raw):
        self.raw = bytearray(raw)
        self.header = bytearray(raw[:0x4000])
        h = self.header
        self.arm9_off, self.arm9_entry, self.arm9_ram, self.arm9_size = struct.unpack_from('<IIII', h, 0x20)
        self.arm7_off, self.arm7_entry, self.arm7_ram, self.arm7_size = struct.unpack_from('<IIII', h, 0x30)
        self.fnt_off, self.fnt_size, self.fat_off, self.fat_size = struct.unpack_from('<IIII', h, 0x40)
        self.ovt9_off, self.ovt9_size, self.ovt7_off, self.ovt7_size = struct.unpack_from('<IIII', h, 0x50)
        self.banner_off = u32(h, 0x68)
        nfiles = self.fat_size // 8
        self.fat = [struct.unpack_from('<II', raw, self.fat_off + i * 8) for i in range(nfiles)]
        self.file_data = [bytes(raw[s:e]) for s, e in self.fat]
        # arm9 may have the 12-byte nitrocode footer after arm9_size
        a9end = self.arm9_off + self.arm9_size
        self.arm9 = bytes(raw[self.arm9_off:a9end])
        self.arm9_footer = b''
        if u32(raw, a9end) == 0xDEC00621:
            self.arm9_footer = bytes(raw[a9end:a9end + 12])
        self.arm7 = bytes(raw[self.arm7_off:self.arm7_off + self.arm7_size])
        self.ovt9 = bytearray(raw[self.ovt9_off:self.ovt9_off + self.ovt9_size])
        self.ovt7 = bytearray(raw[self.ovt7_off:self.ovt7_off + self.ovt7_size])
        self.fnt = bytes(raw[self.fnt_off:self.fnt_off + self.fnt_size])
        self.banner = bytes(raw[self.banner_off:self.banner_off + 0xA00]) if self.banner_off else b''
        self.paths = {}  # file id -> path
        self._walk(0xF000, '')
        self.overlay9_ids = [u32(self.ovt9, i * 32 + 24) for i in range(len(self.ovt9) // 32)]
        for i, fid in enumerate(self.overlay9_ids):
            self.paths.setdefault(fid, 'overlay9/overlay_%04d.bin' % i)

    @classmethod
    def load(cls, path):
        with open(path, 'rb') as f:
            return cls(f.read())

    def _walk(self, dir_id, prefix):
        fnt = self.fnt
        e = (dir_id & 0xFFF) * 8
        sub_off, first_id = struct.unpack_from('<IH', fnt, e)
        o = sub_off
        fid = first_id
        while True:
            t = fnt[o]
            o += 1
            if t == 0:
                break
            ln = t & 0x7F
            name = fnt[o:o + ln].decode('ascii', 'replace')
            o += ln
            if t & 0x80:
                sub = u16(fnt, o)
                o += 2
                self._walk(sub, prefix + name + '/')
            else:
                self.paths[fid] = prefix + name
                fid += 1

    def id_of(self, path):
        for k, v in self.paths.items():
            if v == path:
                return k
        raise KeyError(path)

    def get(self, path):
        return self.file_data[self.id_of(path)]

    def replace(self, path_or_id, data):
        fid = path_or_id if isinstance(path_or_id, int) else self.id_of(path_or_id)
        self.file_data[fid] = bytes(data)

    def save(self, out_path, arm9=None):
        """Rebuild ROM: header, arm9, ovt9, arm7, fnt, fat, banner, files (in original order)."""
        arm9 = self.arm9 if arm9 is None else arm9

        def align(buf, a=0x200):
            while len(buf) % a:
                buf.append(0xFF)

        out = bytearray(self.header)
        align(out, 0x4000)
        h = out
        # arm9
        struct.pack_into('<I', h, 0x20, len(out))
        struct.pack_into('<I', h, 0x2C, len(arm9))
        out += arm9 + self.arm9_footer
        align(out)
        # ovt9
        struct.pack_into('<II', h, 0x50, len(out) if self.ovt9 else 0, len(self.ovt9))
        out += self.ovt9
        align(out)
        # overlay files go in ID order right after (original layout keeps them here)
        order = sorted(range(len(self.file_data)), key=lambda i: self.fat[i][0])
        ov_ids = set(self.overlay9_ids)
        newfat = [None] * len(self.file_data)
        for i in order:
            if i in ov_ids:
                newfat[i] = (len(out), len(out) + len(self.file_data[i]))
                out += self.file_data[i]
                align(out)
        # arm7
        struct.pack_into('<I', h, 0x30, len(out))
        struct.pack_into('<I', h, 0x3C, len(self.arm7))
        out += self.arm7
        align(out)
        struct.pack_into('<II', h, 0x58, len(out) if self.ovt7 else 0, len(self.ovt7))
        out += self.ovt7
        align(out)
        # fnt
        struct.pack_into('<II', h, 0x40, len(out), len(self.fnt))
        out += self.fnt
        align(out)
        fat_pos = len(out)
        struct.pack_into('<II', h, 0x48, fat_pos, len(self.file_data) * 8)
        out += b'\x00' * (len(self.file_data) * 8)
        align(out)
        if self.banner:
            struct.pack_into('<I', h, 0x68, len(out))
            out += self.banner
            align(out)
        for i in order:
            if i in ov_ids:
                continue
            newfat[i] = (len(out), len(out) + len(self.file_data[i]))
            out += self.file_data[i]
            align(out, 4)
        for i, (s, e) in enumerate(newfat):
            struct.pack_into('<II', out, fat_pos + i * 8, s, e)
        struct.pack_into('<I', h, 0x80, len(out))  # total used rom size
        # device capacity
        cap = 0
        while (0x20000 << cap) < len(out):
            cap += 1
        h[0x14] = max(h[0x14], cap)
        total = 0x20000 << h[0x14]
        out += b'\xFF' * (total - len(out))
        struct.pack_into('<H', h, 0x15E, crc16(h[:0x15E]))
        out[:0x4000] = h[:0x4000] if len(h) >= 0x4000 else h
        with open(out_path, 'wb') as f:
            f.write(out)
        return out


def main():
    cmd = sys.argv[1]
    rom = NDSRom.load(sys.argv[2])
    if cmd == 'list':
        for fid in sorted(rom.paths):
            s, e = rom.fat[fid]
            print('%4d %08X %8d %s' % (fid, s, e - s, rom.paths[fid]))
    elif cmd == 'extract':
        out = sys.argv[3]
        for fid, p in rom.paths.items():
            fp = os.path.join(out, 'data', p) if not p.startswith('overlay9/') else os.path.join(out, p)
            os.makedirs(os.path.dirname(fp), exist_ok=True)
            with open(fp, 'wb') as f:
                f.write(rom.file_data[fid])
        with open(os.path.join(out, 'arm9.bin'), 'wb') as f:
            f.write(rom.arm9)
        with open(os.path.join(out, 'arm7.bin'), 'wb') as f:
            f.write(rom.arm7)
        with open(os.path.join(out, 'y9.bin'), 'wb') as f:
            f.write(rom.ovt9)
        with open(os.path.join(out, 'header.bin'), 'wb') as f:
            f.write(rom.header[:0x200])


if __name__ == '__main__':
    main()
