"""Compare examples/fleet_episode.py output (100 reps) against the B74 summary arm.
usage: python -I cmp_b74.py OUTDIR SUMMARY_JSON POLICY DEFENSE SCENARIO
Recomputes campaign()-style aggregates from episodes.csv / trace.csv with the same summation order
and reports exact (==) and max-abs-diff comparisons for every shared scalar and the per-window path."""
import csv, json, sys
out, summ, pol, dfn, scn = sys.argv[1:6]
N = 10
eps = list(csv.DictReader(open(f"{out}/episodes.csv")))
tr = list(csv.DictReader(open(f"{out}/trace.csv")))
runs = len(eps); H = int(eps[0]["horizon"])
d = json.load(open(summ))
arm = [s for s in d["summary"] if (s["policy"], s["defense"], s["scenario"]) == (pol, dfn, scn)]
assert len(arm) == 1, arm
s = arm[0]
print(f"B74 summary runs={d['runs']} seed={d['seed']}; arm id={s['id']} {pol}/{dfn}/{scn} H={s['horizon']} B={s['budget']} F={s['fine']}")
print(f"wrapper: runs={runs} H={H}")
def msum(key, f=float):
    m = 0.
    for r in eps: m = m + f(r[key])
    return m / runs
res = []
def chk(name, mine, ref):
    exact = mine == ref
    diff = abs(mine - ref) if ref is not None else None
    res.append(exact)
    print(f"  {name:12s} wrapper={mine!r:28} B74={ref!r:28} exact={exact} |diff|={diff}")
for k in ("raw", "unrecovered", "net", "audits", "unused", "distortion", "surplus"):
    chk(k, msum(k), s[k])
NH = N * H
for k in ("violation", "over", "under", "mixed"):
    cnt = 0.
    for r in eps: cnt = cnt + round(float(r[k]) * NH)
    chk(k, (cnt / runs) / NH, s[k])
# p95 and interval from per-rep unrecovered
from math import ceil, sqrt
losses = sorted(float(r["unrecovered"]) for r in eps)
chk("p95", losses[ceil(.95 * runs) - 1], s["p95"])
# path
ps = [[0.] * 7 for _ in range(H)]
cols = ["unrecovered", "violation", "over", "under", "mixed", "auditBel", "audits"]
for r in tr:
    k = int(r["window"]) - 1
    for j, c in enumerate(cols): ps[k][j] += float(r[c])
path = [[k + 1, v[0] / runs, *[v[j] / runs / N for j in range(1, 6)], v[6] / runs] for k, v in enumerate(ps)]
mx = max(abs(a - b) for p, q in zip(path, s["path"]) for a, b in zip(p, q))
ex = all(a == b for p, q in zip(path, s["path"]) for a, b in zip(p, q))
print(f"  path ({H} windows x 8): exact={ex} max|diff|={mx}")
res.append(ex)
print(f"RESULT: {sum(res)}/{len(res)} exact")
