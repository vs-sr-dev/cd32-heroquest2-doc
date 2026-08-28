#!/usr/bin/env python3
"""Build notes/file-inventory.md: every file with LBA, size, timestamp, SHA-1,
the RNC variant it uses and the size it unpacks to.

    python tools/inventory.py <image.iso> _work/files _work/unpacked
"""
import sys, os, struct, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from isoread import SECTOR, parse, walk
import rnc1x


def main():
    img, src, dst = sys.argv[1], sys.argv[2], sys.argv[3]
    data = open(img, 'rb').read()
    pvd = data[16 * SECTOR:17 * SECTOR]
    root = parse(pvd[156:190])
    entries = []
    walk(data, root['lba'], root['size'], '', entries)
    print("| LBA | bytes | unpacked | timestamp | packing | SHA-1 | path |")
    print("|---:|---:|---:|---|---|---|---|")
    for e in sorted(entries, key=lambda x: x['path'].lower()):
        if e['dir']:
            print("| %d | %d | | %s | | | `%s/` |" % (e['lba'], e['size'], e['ts'], e['path']))
            continue
        rel = e['path'].lstrip('/')
        body = data[e['lba'] * SECTOR: e['lba'] * SECTOR + e['size']]
        h = hashlib.sha1(body).hexdigest()
        un, how = '', 'raw'
        p = os.path.join(dst, rel)
        outs = []
        if os.path.exists(p):
            outs = [p]
        else:
            d0 = os.path.dirname(p)
            base = os.path.basename(p)
            if os.path.isdir(d0):
                outs = [os.path.join(d0, f) for f in sorted(os.listdir(d0))
                        if f.startswith(base + '.')]
        if outs:
            tot = sum(os.path.getsize(o) for o in outs)
            if tot != e['size']:
                un = str(tot)
                try:
                    _, how = rnc1x.auto(body)
                    how = 'RNC 1, ' + how
                except Exception:
                    how = 'container' if len(outs) > 1 else 'RNC 1'
                if len(outs) > 1:
                    how = 'container of %d, RNC 1' % len(outs)
        print("| %d | %d | %s | %s | %s | `%s` | `%s` |" %
              (e['lba'], e['size'], un, e['ts'], how, h, e['path']))


if __name__ == '__main__':
    main()
