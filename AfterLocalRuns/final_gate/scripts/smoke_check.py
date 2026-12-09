"""Checks used by run_smoke.sh. Each prints PASS or FAIL and exits non-zero on failure.

  bench  --smoke <dir> --saved <course_package/results/A_rule_benchmark/highs>
         The 2-day smoke benchmark must equal the first two days of the saved 60-day run
         (operating margin, fee share and net settlement for 2 days x 4 policies x 5 owners).
  adapter --prepared <inputs/B_historical_prepared> --a-root <repos/A_2c542f3>
         The Game 2 inputs were prepared by B's adapter (historical/prepare.py at eb7beea) from a git
         checkout of A at 2c542f3 (manifest: verified=true). The archive copy of A has no .git, so this
         check recomputes the SHA-256 of A's three source files and of the prepared copies instead.
  hist   --rerun <dir> --saved <course_package/results/B_historical>
         Game 2 experiments 39/41/45 rerun from the prepared inputs must equal the saved outputs line for line,
         except the header line that records the numpy/scipy versions used.
  fleet  --dat <74-fleet-resilience.dat> --b-root <repos/B_59fbe09>
         The rerun of experiment 74 at its documented defaults must match B's archived
         fingerprint (every numeric row, rounded to 1e-5).
"""
import argparse, hashlib, importlib.util, json, sys
from pathlib import Path


def bench(a):
    import pandas as pd
    sm = pd.read_csv(a.smoke / "owner_day.csv")
    full = pd.read_csv(a.saved / "owner_day.csv")
    full = full[full.day.isin(sm.day.unique())]
    m = sm.merge(full, on=["day", "policy", "owner"], suffixes=("_s", "_f"))
    mx = max(float((m[c + "_s"] - m[c + "_f"]).abs().max()) for c in ("operating_margin", "fee_share", "net_settlement"))
    ok = len(m) == 40 and len(sm) == 40 and mx <= 1e-6
    print(f"{'PASS' if ok else 'FAIL'} smoke benchmark: {len(m)} owner-day rows matched (expected 40); max |diff| {mx:.3g}")
    return 0 if ok else 1


PIN_A = "2c542f3d733c2d76a79e57013b801dced9c2a47c"
SOURCES = {"hourly.csv": "results/strategic_violations/hourly.csv",
           "coordination.csv": "results/coordination_information/daily.csv",
           "beliefs.csv": "results/matched_beliefs/daily.csv"}
HIST = ("39-historical-strategic-response", "41-historical-sequential-budget", "45-historical-monitor-design")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def adapter(a):
    man = json.loads((a.prepared / "manifest.json").read_text())
    ok = man.get("verified") is True and man.get("upstream_commit") == PIN_A and not man.get("dirty")
    for name, src in SOURCES.items():
        h = man["files"][name]
        ok &= sha(a.prepared / name) == h and sha(a.a_root / src) == h
    print(f"{'PASS' if ok else 'FAIL'} adapter inputs: manifest verified={man.get('verified')} at A {man.get('upstream_commit', '')[:7]}; "
          f"3 prepared files equal A's committed outputs by SHA-256")
    return 0 if ok else 1


def hist(a):
    # The second header line records the numpy/scipy versions of the interpreter that ran the experiment
    # ("# script=... numpy=2.5.5 scipy=1.18.1" in the saved run). Every other line must be identical.
    byte, data_only = 0, 0
    for x in HIST:
        r, s = (a.rerun / f"{x}.dat").read_text().splitlines(), (a.saved / f"{x}.dat").read_text().splitlines()
        if r == s:
            byte += 1
        elif len(r) == len(s) and all(u == v or (u.startswith("# script=") and v.startswith("# script="))
                                      for u, v in zip(r, s)):
            data_only += 1
    ok = byte + data_only == len(HIST)
    note = f"{byte}/3 byte-identical" + (f", {data_only}/3 identical except the recorded numpy/scipy version line" if data_only else "")
    print(f"{'PASS' if ok else 'FAIL'} Game 2 experiments 39/41/45 vs saved outputs: {note}")
    return 0 if ok else 1


def fleet(a):
    mg = a.b_root / "simulation/multi-generator"
    sys.path.insert(0, str(mg))
    spec = importlib.util.spec_from_file_location("cb", mg / "check-baselines.py")
    cb = importlib.util.module_from_spec(spec); spec.loader.exec_module(cb)
    from python_checks import fingerprint
    h = fingerprint(cb.read_rows(a.dat)); ref = cb.BASELINE[74]
    ok = h == ref
    print(f"{'PASS' if ok else 'FAIL'} fleet experiment 74: fingerprint {h}, reference {ref}")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("bench"); b.add_argument("--smoke", type=Path, required=True); b.add_argument("--saved", type=Path, required=True)
    f = sub.add_parser("fleet"); f.add_argument("--dat", type=Path, required=True); f.add_argument("--b-root", type=Path, required=True)
    d = sub.add_parser("adapter"); d.add_argument("--prepared", type=Path, required=True); d.add_argument("--a-root", type=Path, required=True)
    h = sub.add_parser("hist"); h.add_argument("--rerun", type=Path, required=True); h.add_argument("--saved", type=Path, required=True)
    a = ap.parse_args()
    return {"bench": bench, "fleet": fleet, "adapter": adapter, "hist": hist}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
