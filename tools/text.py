#!/usr/bin/env python3
"""Read the three language files.

Each is the disc's usual shape: a run of big-endian ULONG offsets whose *first*
entry is the length of the table itself, then NUL-terminated strings.  Which
means the string count is `file[0:4] / 4` and costs nothing to read.

    python tools/text.py _work/unpacked/English.Bin            dump
    python tools/text.py _work/unpacked/*.Bin --compare        table stats
"""
import sys, struct, collections


def load(path):
    d = open(path, 'rb').read()
    first = struct.unpack_from('>I', d, 0)[0]
    n = first // 4
    offs = [struct.unpack_from('>I', d, 4 * i)[0] for i in range(n)]
    out = []
    for o in offs:
        if o >= len(d):
            out.append(None)
            continue
        e = d.index(b'\0', o)
        out.append(d[o:e])
    return d, offs, out


def main():
    paths = [a for a in sys.argv[1:] if not a.startswith('--')]
    if '--compare' in sys.argv:
        print("%-16s %8s %6s %8s %8s %8s %6s" %
              ("file", "size", "count", "tablen", "distinct", "high>0x7f", "dup"))
        for p in paths:
            d, offs, strs = load(p)
            hi = sum(1 for s in strs if s and any(b > 0x7F for b in s))
            print("%-16s %8d %6d %8d %8d %8d %6d" %
                  (p.split('/')[-1], len(d), len(offs), offs[0],
                   len(set(offs)), hi, len(offs) - len(set(offs))))
        return
    for p in paths:
        d, offs, strs = load(p)
        print("== %s: %d bytes, %d entries, table %d bytes" % (p, len(d), len(offs), offs[0]))
        for i, (o, s) in enumerate(zip(offs, strs)):
            print("%4d  %06x  %s" % (i, o, repr(s.decode('latin1'))[1:-1] if s is not None else '<out of range>'))


if __name__ == '__main__':
    main()
