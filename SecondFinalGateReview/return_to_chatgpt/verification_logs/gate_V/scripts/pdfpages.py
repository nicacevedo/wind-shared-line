import re, sys, zlib
def pages(p):
    d = open(p, 'rb').read()
    # count /Type /Page objects (not /Pages) in raw and in decompressed object streams
    n = len(re.findall(rb'/Type\s*/Page(?![s\w])', d))
    for m in re.finditer(rb'stream\r?\n(.*?)endstream', d, re.S):
        try: n += len(re.findall(rb'/Type\s*/Page(?![s\w])', zlib.decompress(m.group(1))))
        except Exception: pass
    counts = [int(x) for x in re.findall(rb'/Type\s*/Pages[^>]*?/Count\s+(\d+)', d)] + [int(x) for x in re.findall(rb'/Count\s+(\d+)[^>]*?/Type\s*/Pages', d)]
    return n, counts
for p in sys.argv[1:]: print(p, 'page objects=%d, /Pages /Count=%s' % pages(p))
