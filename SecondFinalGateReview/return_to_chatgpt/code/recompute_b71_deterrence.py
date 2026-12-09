"""B71 deterrence decomposition: belief learners (and random/nash0 reporters) with 0 vs 50 audits under D0.

Reruns the pinned engine (B @ 59fbe09, seed 20261210, 100 seeds) and splits the exposure reduction
from audits into deterrence (lower raw positive gain, i.e. changed reports) and recovery
(audited gain) per seed.  Values are compared with the committed 71 summary.
Usage: python3 -I code/recompute_b71_deterrence.py --pinned code/pinned_B_59fbe09 --b71 <71-fleet-strategies-summary.json> --out experiment_results/claims
"""
import argparse, csv, json, sys
from concurrent.futures import ProcessPoolExecutor
from math import sqrt
from pathlib import Path

SEED = 20261210


def init(p):
    sys.path.insert(0, p)
    global fleet
    import fleet


def ep(args):
    pol, B, rep = args
    m, _ = fleet.episode((pol, 'D0', 'stationary', 50, B, 1200), rep, SEED)
    return pol, B, rep, m


def ci(x):
    n = len(x); mu = sum(x) / n; sd = sqrt(sum((v - mu) ** 2 for v in x) / (n - 1)); h = 1.96 * sd / sqrt(n)
    return mu, mu - h, mu + h


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--pinned', required=True); ap.add_argument('--b71', required=True); ap.add_argument('--out', required=True)
    a = ap.parse_args()
    with ProcessPoolExecutor(initializer=init, initargs=(a.pinned,)) as ex:
        res = list(ex.map(ep, [(p, B, r) for p in ('belief', 'random', 'nash0') for B in (0, 50) for r in range(100)], chunksize=20))
    committed = {(r['policy'], r['budget']): r for r in json.loads(Path(a.b71).read_text())['summary']}
    rows = []; fails = 0
    for p in ('belief', 'random', 'nash0'):
        E = {B: {rep: m for q, b, rep, m in res if q == p and b == B} for B in (0, 50)}
        for B in (0, 50):
            raw = [E[B][r][0] for r in range(100)]; un = [E[B][r][1] for r in range(100)]; vi = [E[B][r][3] / 500 for r in range(100)]; us = [E[B][r][7] for r in range(100)]
            c = committed[(p, B)]
            ok = all(abs(x - y) < 1e-6 * max(1, abs(y)) for x, y in ((ci(raw)[0], c['raw']), (ci(un)[0], c['unrecovered']), (ci(vi)[0], c['violation']), (ci(us)[0], c['unused'])))
            fails += not ok
            rows.append(dict(policy=p, budget=B, raw=ci(raw)[0], unrecovered=ci(un)[0], recovered=ci(raw)[0] - ci(un)[0], violation_pct=100 * ci(vi)[0], unused_mwh=ci(us)[0], equals_committed=ok))
        det = ci([E[0][r][0] - E[50][r][0] for r in range(100)]); rec = ci([E[50][r][0] - E[50][r][1] for r in range(100)])
        tot = ci([E[0][r][1] - E[50][r][1] for r in range(100)])
        rows.append(dict(policy=p, budget='0->50 paired', raw=f'deterrence (raw drop) {det[0]:.1f} [{det[1]:.1f}, {det[2]:.1f}]',
                         unrecovered=f'total exposure drop {tot[0]:.1f} [{tot[1]:.1f}, {tot[2]:.1f}]', recovered=f'recovered {rec[0]:.1f} [{rec[1]:.1f}, {rec[2]:.1f}]',
                         violation_pct='', unused_mwh='', equals_committed=''))
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    with open(out / 'B71_deterrence_decomposition.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    for r in rows: print(r)
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
