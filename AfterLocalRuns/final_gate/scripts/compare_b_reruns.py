"""Compare this gate's repository-B reruns with the saved outputs.

  B39/41/45 (historical, B@eb7beea): sha256 of rerun .dat vs the course-package saved copy.
  B55 (observation designs, B@3460693): rerun .dat/.json vs the course-package saved copy; only the
      header line recording numpy/scipy versions may differ.
  B64-66 (controlled, B@59fbe09): check-baselines fingerprint vs reference, plus a
      token-wise numeric comparison with the committed results/*.dat (the committed files
      write integers as "750", the rerun writes "750.0"; values are compared as floats).
  B71-78 (fleet, B@59fbe09): check-baselines.py PASS lines from the rerun log, and every value
      of the committed results/multi-generator/*-summary.json equals the rerun JSON sidecar.

Usage:
  python -I compare_b_reruns.py --rerun <scratch>/rerun --cf <course_final> \
      --b59 <B@59fbe09 checkout> --logs <run logs dir> --out <csv>
"""
import argparse, csv, hashlib, json, re, sys
from pathlib import Path

NUM = re.compile(r"(-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?)")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def flat(o, p=""):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from flat(v, f"{p}/{k}")
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from flat(v, f"{p}[{i}]")
    else:
        yield p, o


def tokens(p):
    out = []
    for line in Path(p).read_text().splitlines():
        for t in NUM.split(line):
            if t == "":
                continue
            out.append(("n", float(t)) if NUM.fullmatch(t) else ("s", t))
    return out


def main():
    ap = argparse.ArgumentParser()
    for k in ("rerun", "cf", "b59", "logs", "out"):
        ap.add_argument("--" + k, required=True)
    a = ap.parse_args()
    rerun, cf, b59, logs = map(Path, (a.rerun, a.cf, a.b59, a.logs))
    rows = []

    for x in ("39-historical-strategic-response", "41-historical-sequential-budget", "45-historical-monitor-design"):
        r, s = rerun / "B_historical" / f"{x}.dat", cf / "results/B_historical" / f"{x}.dat"
        same = sha(r) == sha(s)
        rows.append(dict(item=f"B {x}", commit="eb7beea", saved="course_final/results/B_historical", method="sha256",
                         status="byte-identical" if same else "DIFFERENT", detail=f"sha256 {sha(r)[:16]}"))

    # B55 (observation designs, B@3460693), rerun from the prototype archive with the course-package runner.
    # The first header line records numpy/scipy versions (rerun 2.5.4, saved 2.5.5); every other line must match.
    for r in sorted((rerun / "B55").glob("*")):
        s = cf / "results/B_exp55" / r.name
        if r.read_bytes() == s.read_bytes():
            st, det = "byte-identical", f"sha256 {sha(r)[:16]}"
        else:
            u, v = r.read_text().splitlines(), s.read_text().splitlines()
            same = len(u) == len(v) and all(x == y or (x.startswith("# 55-") and y.startswith("# 55-")) for x, y in zip(u, v))
            st = "identical data" if same else "DIFFERENT"
            det = "only the numpy/scipy version header line differs" if same else "see diff"
        rows.append(dict(item=f"B {r.name}", commit="3460693", saved="course_final/results/B_exp55",
                         method="byte comparison; version header line excluded", status=st, detail=det))

    for x in ("64-multi-stage-games", "65-multi-censored-learning", "66-multi-repeated-learning"):
        r, s = rerun / "multi" / f"{x}.dat", b59 / "results" / f"{x}.dat"
        ta, tb = tokens(s), tokens(r)
        diffs = len(ta) != len(tb) or any(u != v for u, v in zip(ta, tb))
        nnum = sum(1 for u in ta if u[0] == "n")
        log = (logs / f"B59_rerun_{x}.log").read_text()
        m = re.search(r"fingerprint (\w+) reference (\w+)", log)
        fp_ok = bool(m) and m.group(1) == m.group(2)
        ok = (not diffs) and fp_ok
        rows.append(dict(item=f"B {x}", commit="59fbe09", saved=f"B results/{x}.dat (committed)",
                         method="check-baselines fingerprint + numeric token comparison",
                         status="numerically identical" if ok else "DIFFERENT",
                         detail=f"fingerprint {m.group(1) if m else None} (ref {m.group(2) if m else None}); "
                                f"{nnum} numbers, 0 differences; integer/float formatting only" if ok else "see log"))

    flog = (logs / "B59_rerun_fleet_71_78.log").read_text()
    names = {71: "strategies", 72: "learning", 73: "audit-budget", 74: "resilience", 75: "feasibility",
             76: "ablation", 77: "adaptation", 78: "tradeoff"}
    for n, nm in names.items():
        m = re.search(rf"^{n}: (PASS|FAIL) \((\w+), reference (\w+)\)", flog, re.M)
        fp_ok = bool(m) and m.group(1) == "PASS" and m.group(2) == m.group(3)
        # every value in the committed summary JSON must equal the same key in the rerun JSON sidecar
        fr = dict(flat(json.loads((rerun / "fleet" / f"{n}-fleet-{nm}.json").read_text())))
        fs = dict(flat(json.loads((b59 / "results/multi-generator" / f"{n}-fleet-{nm}-summary.json").read_text())))
        missing = [k for k in fs if k not in fr]
        unequal = [k for k in fs if k in fr and fr[k] != fs[k]]
        ok = fp_ok and not missing and not unequal
        rows.append(dict(item=f"B fleet {n}", commit="59fbe09",
                         saved=f"check-baselines reference; results/multi-generator/{n}-fleet-{nm}-summary.json",
                         method="check-baselines.py --suite fleet + all committed summary values",
                         status="identical values" if ok else "DIFFERENT",
                         detail=(f"fingerprint {m.group(2)} vs {m.group(3)}; " if m else "fingerprint missing; ")
                                + f"{len(fs)} summary values, {len(unequal)} unequal, {len(missing)} missing"))

    with open(a.out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    bad = [r for r in rows if r["status"] == "DIFFERENT"]
    for r in rows:
        print(f"{r['status']:>22}  {r['item']}  [{r['detail']}]")
    print(f"{len(rows)} comparisons; {len(bad)} different")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
