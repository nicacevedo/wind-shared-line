"""Run examples/fleet_episode.py (CLI, via subprocess) for every arm of B's fleet summaries 71-78
and compare its episodes.csv/trace.csv aggregates with the committed summary JSON.
usage: python -I sweep_fleet.py ARCHIVE_ROOT PYTHON OUTROOT RESULT_CSV [experiment numbers...]"""
import csv, json, subprocess, sys, time
from math import ceil, sqrt
from pathlib import Path
root, py, outroot, rescsv = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]), sys.argv[4]
exps = [int(x) for x in sys.argv[5:]] or list(range(71, 79))
N = 10
names = {71: "strategies", 72: "learning", 73: "audit-budget", 74: "resilience", 75: "feasibility", 76: "ablation", 77: "adaptation", 78: "tradeoff"}
def total(v):
    r = 0.0
    for x in v: r += x
    return r
def interval(x):
    m = total(x) / len(x); n = len(x); se = sqrt(total([(v - m) ** 2 for v in x]) / (n - 1) / n) if n > 1 else 0
    return [m, m - 1.96 * se, m + 1.96 * se]
rows = []
for e in exps:
    d = json.load(open(root / f"repos/B_59fbe09/results/multi-generator/{e}-fleet-{names[e]}-summary.json"))
    runs, seed = d["runs"], d["seed"]
    for s in d["summary"]:
        out = outroot / f"b{e}_arm{s['id']:02d}"
        cmd = [py, "-I", "examples/fleet_episode.py", "--policy", s["policy"], "--defense", s["defense"], "--scenario", s["scenario"],
               "--horizon", str(s["horizon"]), "--budget", str(s["budget"]), "--fine", str(s["fine"]), "--reps", str(runs), "--seed", str(seed), "--out", str(out)]
        t0 = time.time(); p = subprocess.run(cmd, cwd=root, capture_output=True, text=True); dt = time.time() - t0
        row = dict(exp=e, arm=s["id"], policy=s["policy"], defense=s["defense"], scenario=s["scenario"], horizon=s["horizon"], budget=s["budget"], fine=s["fine"],
                   reps=runs, exit=p.returncode, seconds=round(dt, 2), cmd=" ".join(cmd))
        if p.returncode:
            row.update(exact_fields="", mismatched=f"EXIT {p.returncode}: {p.stderr.strip().splitlines()[-1] if p.stderr.strip() else ''}"); rows.append(row); continue
        eps = list(csv.DictReader(open(out / "episodes.csv"))); tr = list(csv.DictReader(open(out / "trace.csv")))
        H = s["horizon"]; NH = N * H
        mine = {}
        for k in ("raw", "unrecovered", "net", "audits", "unused", "distortion", "surplus"):
            mine[k] = total([float(r[k]) for r in eps]) / runs
        for k in ("violation", "over", "under", "mixed"):
            mine[k] = (total([float(round(float(r[k]) * NH)) for r in eps]) / runs) / NH
        per = {}
        for r in tr:
            per.setdefault(r["rep"], []).append(float(r["auditBel"]))
        mine["auditBel"] = total([total(v) for v in per.values()]) / runs / NH
        losses = sorted(float(r["unrecovered"]) for r in eps)
        mine["p95"] = losses[ceil(.95 * runs) - 1]
        iv = interval(losses)
        bad = [k for k in mine if mine[k] != s[k]] + [f"interval[{i}]" for i in range(3) if iv[i] != s["interval"][i]]
        row.update(exact_fields=len(mine) + 3 - len(bad), mismatched=";".join(f"{k}" for k in bad))
        row["unrecovered_mean"] = mine["unrecovered"]; row["violation"] = mine["violation"]
        rows.append(row)
        print(f"B{e} arm {s['id']:2d} {s['policy']:6s} {s['defense']:17s} {s['scenario']:14s} H={H:3d} B={s['budget']:3d} F={s['fine']:5} exit={p.returncode} "
              f"exact={row['exact_fields']}/{len(mine)+3} {'OK' if not bad else 'MISMATCH ' + row['mismatched']} ({dt:.2f}s)", flush=True)
keys = list(dict.fromkeys(k for r in rows for k in r))
with open(rescsv, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); w.writerows(rows)
ok = sum(1 for r in rows if r["exit"] == 0 and not r["mismatched"])
print(f"SWEEP: {len(rows)} arms; {ok} reproduce all 16 compared summary fields exactly; {len(rows) - ok} not")
sys.exit(0 if ok == len(rows) else 1)
