"""For each line of the canonical body that differs from the verified TeX, list number tokens
(using number_coverage.py's own tokenizer/cleaning) and the passing ledger rows whose text carries each token."""
import csv, difflib, re, sys, importlib.util
spec = importlib.util.spec_from_file_location('nc', sys.argv[1]); nc = importlib.util.module_from_spec(spec); spec.loader.exec_module(nc)
old = open(sys.argv[2]).read().splitlines(); new = open(sys.argv[3]).read().splitlines()
rows = [r for r in csv.DictReader(open(sys.argv[4])) if r['result'] == 'pass']
idx = {}
for r in rows:
    for t in nc.numbers(r['reported_value'] + ' ' + r['claim']):
        n = nc.norm(t)
        if n: idx.setdefault(n, []).append(r['claim_id'])
def clean(s):
    s = re.sub(r"\\(?:cite|ref|label|includegraphics|href|url|vspace|hspace|setlength)\*?(?:\[[^\]]*\])?\{[^}]*\}", " ", s)
    s = re.sub(r"\\(?:sect|sub)\{[a-h]\)\}", " ", s)
    return s
end = next(i for i, l in enumerate(new) if r'\begin{thebibliography}' in l)
sm = difflib.SequenceMatcher(a=old, b=new, autojunk=False)
oldtok = set()
for l in old[:next(i for i, l in enumerate(old) if r'\begin{thebibliography}' in l)]:
    for t in nc.numbers(clean(l)): oldtok.add(nc.norm(t))
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == 'equal': continue
    for j in range(j1, min(j2, end)):
        toks = nc.numbers(clean(new[j]))
        print(f'--- canonical line {j+1} ({tag}); old lines {i1+1}-{i2}')
        oldline_toks = [nc.norm(t) for k in range(i1, i2) for t in nc.numbers(clean(old[k]))]
        for t in toks:
            n = nc.norm(t)
            print(f'   {t!r:>10}  ledger rows: {",".join(idx.get(n, [])) or "NONE"}  | in same old line: {"yes" if n in oldline_toks else "no"} | elsewhere in old body: {"yes" if n in oldtok else "no"}')
