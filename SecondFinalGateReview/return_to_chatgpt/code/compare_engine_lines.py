"""Compare text lines per page between the pdfTeX build of the report (canonical main.pdf) and a tectonic/XeTeX build of
the same source, to check that tectonic free-space measurements are a conservative proxy (XeTeX lines >= pdfTeX lines).
Uses macOS PDFKit through code/pdf_page_text.js (osascript). Usage:
  python3 -I code/compare_engine_lines.py <pdfTeX pdf> <XeTeX pdf>
"""
import subprocess, sys
from pathlib import Path

JS = Path(__file__).resolve().with_name('pdf_page_text.js')


def lines(pdf):
    out = subprocess.run(['osascript', '-l', 'JavaScript', str(JS), str(Path(pdf).resolve())], capture_output=True, text=True, check=True).stdout
    pages = out.split('=====PAGE ')[1:]
    return [sum(1 for l in p.split('\n', 1)[1].splitlines() if l.strip()) for p in pages]


a, b = lines(sys.argv[1]), lines(sys.argv[2])
print(f'pages: pdfTeX {len(a)}, XeTeX {len(b)}')
for i, (x, y) in enumerate(zip(a, b), 1):
    print(f'p{i}: pdfTeX {x} lines, XeTeX {y} lines' + ('' if x <= y else '  <-- pdfTeX longer'))
print('pdfTeX <= XeTeX on every page:', all(x <= y for x, y in zip(a, b)) and len(a) <= len(b))
