"""Run one Game 3 fleet episode (or a small batch) and save its per-window trace.

This is a thin command-line wrapper around repository B's fleet model
(repos/B_59fbe09/simulation/multi-generator/fleet.py, function `episode`). It adds no model logic:
the arm tuple (policy, defense, scenario, horizon, budget, fine) and the seeding are exactly those
used by experiments 71-78, so `--rep r --seed 20261210` reproduces replication r of those experiments.

Example (defense D2 against belief-learning owners, stationary condition, 50 windows, 50 audits):
  python examples/fleet_episode.py --policy belief --defense D2 --scenario stationary --reps 5 --out fleet_demo

Owner policies : truth random fixed nash0 belief q over under
Defenses       : D0 D1 D2 D3 uniform omnibus-risk weighted-uniform optional-omnibus optional-economic
Conditions     : nominal stationary shift noise rare holdout defense-switch

Outputs in --out:
  episodes.csv : one row per replication (columns as in B's summaries; rates are per owner-window)
  trace.csv    : one row per replication x window
"""
import argparse, csv, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "repos/B_59fbe09/simulation/multi-generator"))
import fleet  # noqa: E402

POLICIES = ("truth", "random", "fixed", "nash0", "belief", "q", "over", "under")
DEFENSES = ("D0", "D1", "D2", "D3", "uniform", "omnibus-risk", "weighted-uniform", "optional-omnibus", "optional-economic")
SCENARIOS = ("nominal", "stationary", "shift", "noise", "rare", "holdout", "defense-switch")
TRACE = ["unrecovered", "violation", "over", "under", "mixed", "auditBel", "audits"]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--policy", choices=POLICIES, default="belief")
    ap.add_argument("--defense", choices=DEFENSES, default="D2")
    ap.add_argument("--scenario", choices=SCENARIOS, default="stationary")
    ap.add_argument("--horizon", type=int, default=50, help="audit windows per episode")
    ap.add_argument("--budget", type=int, default=50, help="audits per episode (hard cap)")
    ap.add_argument("--fine", type=float, default=1200)
    ap.add_argument("--rep", type=int, default=0, help="first replication index")
    ap.add_argument("--reps", type=int, default=1, help="number of replications")
    ap.add_argument("--seed", type=int, default=20261210)
    ap.add_argument("--out", type=Path, default=Path("fleet_demo"))
    a = ap.parse_args()
    # Reject settings the engine cannot run (it would stop with an assertion or a division error otherwise).
    if a.reps < 1: ap.error('--reps must be at least 1')
    if a.rep < 0: ap.error('--rep must be non-negative')
    if a.horizon < 1: ap.error('--horizon must be at least 1 window')
    if not 0 <= a.budget <= 3 * a.horizon: ap.error('--budget must be between 0 and 3 x horizon (at most 3 audits per window)')
    if a.fine < 0: ap.error('--fine must be non-negative')
    if not 0 <= a.seed < 2**32: ap.error('--seed must be in [0, 2**32), as in the engine campaign()')
    arm = (a.policy, a.defense, a.scenario, a.horizon, a.budget, a.fine)
    N, H = fleet.N, a.horizon
    a.out.mkdir(parents=True, exist_ok=True)
    rows, trace = [], []
    for rep in range(a.rep, a.rep + a.reps):
        m, path = fleet.episode(arm, rep, a.seed)
        rows.append(dict(rep=rep, policy=a.policy, defense=a.defense, scenario=a.scenario, horizon=H, budget=a.budget,
                         fine=a.fine, unrecovered=m[1], raw=m[0], net=m[2], violation=m[3] / (N * H), audits=m[4],
                         falseAlarm=m[5] / m[6] if m[6] else "", unused=m[7], distortion=m[8], surplus=m[9],
                         over=m[12] / (N * H), under=m[13] / (N * H), mixed=m[14] / (N * H)))
        trace += [dict(rep=rep, window=w + 1, **dict(zip(TRACE, t))) for w, t in enumerate(path)]
    for name, data in (("episodes.csv", rows), ("trace.csv", trace)):
        with (a.out / name).open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(data[0])); w.writeheader(); w.writerows(data)
    mean = lambda k: sum(r[k] for r in rows) / len(rows)  # noqa: E731
    print(f"arm {arm}, {len(rows)} replication(s) from rep {a.rep}, seed {a.seed}")
    print(f"mean unrecovered gain ${mean('unrecovered'):,.0f}/episode; violation rate {mean('violation'):.1%}; "
          f"audits {mean('audits'):.1f}; unused feasible export {mean('unused'):.1f} MWh")
    print(f"wrote {a.out / 'episodes.csv'} and {a.out / 'trace.csv'}")


if __name__ == "__main__":
    main()
