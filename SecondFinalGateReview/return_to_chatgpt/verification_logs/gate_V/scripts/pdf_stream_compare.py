"""Compare decompressed stream contents of two PDFs (ignores metadata such as dates/IDs)."""
import re, sys, zlib, hashlib
def streams(p):
    d = open(p, 'rb').read(); out = []
    for m in re.finditer(rb'stream\r?\n(.*?)endstream', d, re.S):
        b = m.group(1)
        try: b = zlib.decompress(b)
        except Exception: pass
        out.append(hashlib.sha256(b).hexdigest())
    return out
a, b = streams(sys.argv[1]), streams(sys.argv[2])
print('streams', len(a), len(b), '| identical multiset:', sorted(a) == sorted(b), '| in-order identical:', a == b)
print('only in first', len(set(a) - set(b)), 'only in second', len(set(b) - set(a)))
