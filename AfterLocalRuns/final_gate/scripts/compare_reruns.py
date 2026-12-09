"""Compare this gate's reruns of the course-package (C) scripts with C's saved outputs.

Usage: python -I compare_reruns.py --saved <course_final/results> --rerun <scratch rerun dir> --out reruns_vs_saved.csv
Numeric CSV columns are compared with max absolute difference; other files by SHA-256.
Runtime columns ('seconds') and metadata timestamps are excluded because they record wall time.
"""
import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

SKIP_COLS = {"seconds"}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def compare_csv(a, b, keys=None):
    x, y = pd.read_csv(a), pd.read_csv(b)
    if keys:
        x, y = x.sort_values(keys).reset_index(drop=True), y.sort_values(keys).reset_index(drop=True)
    if x.shape != y.shape or list(x.columns) != list(y.columns):
        return f"shape/columns differ {x.shape} vs {y.shape}", float("nan")
    mx = 0.0
    for c in x.columns:
        if c in SKIP_COLS:
            continue
        if pd.api.types.is_numeric_dtype(x[c]) and pd.api.types.is_numeric_dtype(y[c]):
            d = np.nanmax(np.abs(x[c].to_numpy(float) - y[c].to_numpy(float))) if len(x) else 0.0
            if np.isnan(x[c]).sum() != np.isnan(y[c]).sum():
                return f"NaN pattern differs in {c}", float("nan")
            mx = max(mx, float(d) if not np.isnan(d) else 0.0)
        elif not (x[c].astype(str) == y[c].astype(str)).all():
            return f"text differs in {c}", float("nan")
    return "equal" if mx == 0 else "numeric", mx


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--saved", type=Path, required=True)
    ap.add_argument("--rerun", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    S, R = a.saved, a.rerun
    out = []

    def add(name, saved, rerun, status, mx, note=""):
        out.append(dict(item=name, saved=str(saved), rerun=str(rerun), status=status, max_abs_diff=mx, note=note))

    for sub in ("highs", "gurobi_crosscheck"):
        for fn, keys in (("owner_day.csv", ["day", "policy", "owner"]), ("policy_day_diagnostics.csv", ["day", "policy"])):
            st, mx = compare_csv(S / f"A_rule_benchmark/{sub}/{fn}", R / f"A_rule_benchmark/{sub}/{fn}", keys)
            add(f"A_rule_benchmark/{sub}/{fn}", "C saved", "gate rerun", st, mx, "wall-time column 'seconds' excluded")
    for fn in ("matched_policy_comparison.csv", "owner_means.csv", "owner_net_vs_rule.csv",
               "reproduction_vs_committed.csv", "solver_crosscheck_gurobi_vs_highs.csv"):
        st, mx = compare_csv(S / f"A_rule_benchmark/analysis/{fn}", R / f"A_rule_benchmark/analysis/{fn}")
        add(f"A_rule_benchmark/analysis/{fn}", "C saved", "gate rerun", st, mx)
    js, jr = json.loads((S / "A_rule_benchmark/analysis/benchmark_checks.json").read_text()), \
        json.loads((R / "A_rule_benchmark/analysis/benchmark_checks.json").read_text())
    for k in ("convergence", "physical_checks", "rule_thresholds"):
        add(f"benchmark_checks.json:{k}", "C saved", "gate rerun", "equal" if js[k] == jr[k] else "differs", 0.0)
    sv = sorted(p.name for p in (S / "A_learning").glob("*.csv")) + ["learning_checks.json"]
    for fn in sv:
        p1, p2 = S / "A_learning" / fn, R / "A_learning" / fn
        if not p2.exists():
            add(f"A_learning/{fn}", "C saved", "missing in rerun", "missing", float("nan")); continue
        if sha(p1) == sha(p2):
            add(f"A_learning/{fn}", "C saved", "gate rerun", "byte-identical", 0.0)
        elif fn.endswith(".csv"):
            st, mx = compare_csv(p1, p2)
            add(f"A_learning/{fn}", "C saved", "gate rerun", st, mx)
        else:
            j1, j2 = json.loads(p1.read_text()), json.loads(p2.read_text())
            j1.pop("upstream_commit", None); j2.pop("upstream_commit", None)
            add(f"A_learning/{fn}", "C saved", "gate rerun", "equal (excluding upstream path)" if j1 == j2 else "differs", 0.0)
    # Smoke run (first 2 days) against the saved full run.
    sm = pd.read_csv(R / "smoke/owner_day.csv"); full = pd.read_csv(S / "A_rule_benchmark/highs/owner_day.csv")
    full = full[full.day.isin(sm.day.unique())]
    k = ["day", "policy", "owner"]
    m = sm.merge(full, on=k, suffixes=("_s", "_f"))
    mx = max(float(np.abs(m[c + "_s"] - m[c + "_f"]).max()) for c in ("operating_margin", "fee_share", "net_settlement"))
    add("smoke (2 days x 4 policies) vs saved full run", "C saved", "gate smoke rerun",
        "equal" if mx == 0 else "numeric", mx, f"{len(m)} owner-day rows matched")
    with a.out.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    bad = [o for o in out if o["status"] not in ("equal", "byte-identical", "equal (excluding upstream path)")
           and not (o["status"] == "numeric" and o["max_abs_diff"] < 1e-6)]
    for o in out:
        print(f"{o['status']:>32}  {o['max_abs_diff']:.3g}  {o['item']}")
    print(f"{len(out)} comparisons; {len(bad)} outside tolerance 1e-6")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
