"""Compare the per-window mean path from fleet_episode.py trace.csv with block 1 of a fleet .dat (arm ID).
usage: python -I cmp_path.py TRACE_CSV DAT ARM_ID"""
import csv, sys
tr, dat, arm = sys.argv[1], sys.argv[2], sys.argv[3]
N = 10
rows = list(csv.DictReader(open(tr)))
runs = len({r["rep"] for r in rows}); H = max(int(r["window"]) for r in rows)
cols = ["unrecovered", "violation", "over", "under", "mixed", "auditBel", "audits"]
ps = [[0.] * 7 for _ in range(H)]
for r in rows:
    k = int(r["window"]) - 1
    for j, c in enumerate(cols): ps[k][j] += float(r[c])
mine = [[k + 1, v[0] / runs, *[v[j] / runs / N for j in range(1, 6)], v[6] / runs] for k, v in enumerate(ps)]
lines = open(dat).read().split("# block 1 time path")[1].splitlines()
ref = [[float(x) for x in l.split()[1:]] for l in lines if l and not l.startswith("#") and l.split()[0] == arm]
assert len(ref) == H, (len(ref), H)
exact = all(float(repr(a)) == b for p, q in zip(mine, ref) for a, b in zip(p, q))
mx = max(abs(a - b) for p, q in zip(mine, ref) for a, b in zip(p, q))
print(f"runs={runs} H={H}: per-window path (8 cols x {H}) exact={exact} max|diff|={mx}")
sys.exit(0 if exact else 1)
