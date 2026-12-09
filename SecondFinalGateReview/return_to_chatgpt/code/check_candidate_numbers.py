"""Every numeric token that the candidate TeX adds relative to the canonical TeX must appear in the claim ledger.

Fixes the earlier coverage tool's bug (it treated \\% as a comment). Tokens are compared after removing
thousands separators; a token is 'covered' if it appears as a number in any ledger field (claim, report value,
unrounded value, note) or is a structural constant listed below with its justification.
Usage: python3 -I code/check_candidate_numbers.py <canonical.tex> <candidate.tex> <claim_ledger.csv>
"""
import csv, re, sys
from collections import Counter

def body(path):
    t = open(path).read()
    t = t.split('\\begin{document}', 1)[1]
    t = re.sub(r'(?<!\\)%.*', '', t)                  # real comments only
    t = re.sub(r'\\(cite|ref|label|href|url|includegraphics|bibitem)\{[^}]*\}', ' ', t)
    t = t.replace('{,}', ',')
    return t

def nums(t):
    out = []
    for m in re.finditer(r'(?<![A-Za-z\\])-?\d[\d,]*(?:\.\d+)?|(?<![\d])\.\d+', t):
        s = m.group().rstrip(',').replace(',', '').lstrip('-')
        if s:
            out.append(s)
    return Counter(out)

STRUCTURAL = {'1': 'counts/labels', '2': 'counts/labels', '3': 'lecture/section numbers', '13': 'Lectures 13-15', '15': 'Lectures 13-15',
              '18': 'Lecture 18', '20': 'window numbers', '21': 'window blocks', '25': 'window 25', '26': 'switch window 26', '50': 'windows/audits',
              '51': 'window block 51-100', '100': 'seeds/windows', '5': '+/-5 MW offsets', '.1': 'probability .1 / initial estimate', '.8': 'EMA weight .8',
              '.2': 'EMA weight .2', '90': 'derated capacity 90 MW', '2023': 'citation year', '89': 'journal volume', '102947': 'article number',
              '10.1016': 'DOI prefix', '12': 'month', '2026': 'year', '71': 'experiments 71-78', '78': 'experiments 71-78', '13100': 'episodes in equivalence check', '.2023': 'DOI fragment j.ijindorg.2023'}

canon, cand = nums(body(sys.argv[1])), nums(body(sys.argv[2]))
new = sorted([x for x in cand if cand[x] > canon.get(x, 0)], key=lambda x: float(x))   # any token whose count increases
ledger_text = ' '.join(' '.join(r.values()) for r in csv.DictReader(open(sys.argv[3])))
ledger_nums = set(m.replace(',', '').lstrip('-') for m in re.findall(r'-?\d[\d,]*(?:\.\d+)?', ledger_text))
ledger_nums |= {'.' + x.split('.')[1] for x in ledger_nums if x.startswith('0.')}
bad = []
for x in new:
    ok = x in ledger_nums or x in STRUCTURAL
    if not ok:
        # accept rounding of a ledger value at the printed precision (e.g. 63.3 for 63.29)
        try:
            v = float(x); d = len(x.split('.')[1]) if '.' in x else 0
            ok = any(abs(float(y) - v) <= .5 * 10 ** -d + 1e-12 for y in ledger_nums if y.replace('.', '', 1).isdigit())
        except ValueError:
            pass
    print(f"{x:>12}  {'covered' if ok else 'NOT COVERED'}  {STRUCTURAL.get(x, '')}")
    if not ok:
        bad.append(x)
print(f'new numeric tokens: {len(new)}; not covered: {len(bad)} {bad}')
sys.exit(1 if bad else 0)
