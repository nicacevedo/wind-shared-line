"""Measure free vertical space at the end of each report page (tectonic/XeTeX) for the canonical source, the candidate,
and each tested contingency cut. A probe `\\par\\message{FREESPACE p: free=\\pagegoal-\\pagetotal shrink=\\pageshrink}` is
inserted before every \\newpage; one text line is about 12 pt. Requires `tectonic` on PATH.
Usage: python3 -I code/check_page_fit.py <work dir>     (writes the table to stdout)
"""
import re, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]; W = Path(sys.argv[1]); W.mkdir(parents=True, exist_ok=True)
PROBE = '\\par\\message{^^JFREESPACE \\the\\numexpr\\value{page}\\relax: free=\\the\\dimexpr\\pagegoal-\\pagetotal\\relax\\space shrink=\\the\\pageshrink}'
CUTS = {  # name: (page, old, new) -- REPORT_EDITS.md section 1
    'K1': (1, r" They isolate strategic externalities and information limits, not market clearing or enforcement costs.", ""),
    'K5': (5, r"; fixed reporters' reports are unchanged and their exposure differs by \$0.03/window.", r"; fixed reporters' exposure differs by \$0.03/window."),
    'K6': (6, r"(95\% interval, 100 paired replications [\$1,541, \$2,225])", r"([\$1,541, \$2,225])"),
    'K7': (7, r"; 95th-percentile shortfall 630", ""),
    'K8': (8, r" README and DEMO give the commands; the episode runner accepts a seed, replication count and output path.", ""),
}
K6b = (r"A subsequent five-owner", r"A later five-owner")


def measure(name, tex):
    t = tex.replace('\\newpage', PROBE + '\\newpage').replace('\\clearpage\n\\begin{thebibliography}', PROBE + '\\clearpage\n\\begin{thebibliography}')
    (W / f'{name}.tex').write_text(t)
    subprocess.run(['tectonic', '-X', 'compile', f'{name}.tex', '--keep-logs'], cwd=W, capture_output=True)
    log = (W / f'{name}.log').read_text(errors='replace')
    pages = re.search(r'\((\d+) pages', log).group(1)
    fs = {int(m.group(1)): (float(m.group(2)), float(m.group(3))) for m in re.finditer(r'FREESPACE (\d+): free=(-?[\d.]+)pt shrink=([\d.]+)pt', log)}
    return pages, fs, log.count('Overfull')


shutil.copy(ROOT / 'report_inputs' / 'candidate' / 'fleet_paired.pdf', W)
canon = (ROOT / 'report_inputs' / 'canonical' / 'report.tex').read_text()
cand = (ROOT / 'report_inputs' / 'candidate' / 'report_candidate.tex').read_text()
rows = []
for name, tex in (('canonical', canon), ('candidate', cand)):
    pages, fs, ov = measure(name, tex)
    print(f'{name:10s} pages {pages}  overfull {ov}  ' + '  '.join(f'p{p}: {f:.1f} (+{s:.0f})' for p, (f, s) in sorted(fs.items()) if p <= 8))
    if name == 'candidate': base = fs
for k, (page, o, n) in CUTS.items():
    assert cand.count(o) == 1, k
    t = cand.replace(o, n)
    if k == 'K6': assert t.count(K6b[0]) == 1; t = t.replace(*K6b)
    pages, fs, ov = measure(k, t)
    gain = fs[page][0] - base[page][0]
    print(f'{k}: page {page} free {base[page][0]:.1f} -> {fs[page][0]:.1f} pt (gain {gain:.1f}); pages {pages}; overfull {ov}')
