"""Check that the instrumented engine (fleet_logged) equals the pinned engine.

For every arm of campaigns 71-78 at the documented seed (20261210) and run
counts (100; 50 for 78), compare metrics and per-window traces of
fleet.episode (pinned B @ 59fbe09) and fleet_logged.episode with logging ON.
Also recompute each campaign summary with the pinned `fleet.campaign` and
compare every numeric field with the committed summary JSON (path field is not
committed). Exit 1 on any mismatch.

Usage: python3 -I verify_equivalence.py --pinned code/pinned_B_59fbe09 \
         --results <B checkout>/results/multi-generator --out <dir>
"""
import argparse, json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent


def init(pinned):
    sys.path.insert(0, str(HERE)); sys.path.insert(0, pinned)
    global fl, fleet
    import fleet_logged as fl
    fleet = fl.bind(pinned)


def check_arm(args):
    number, idx, arm, runs, seed = args
    bad = 0; nlog = 0
    for rep in range(runs):
        m0, t0 = fleet.episode(arm, rep, seed)
        log = []
        m1, t1 = fl.episode(arm, rep, seed, records=log)
        nlog += sum(1 for x in log if x['kind'] == 'owner')
        if m0 != m1 or t0 != t1:
            bad += 1
    return number, idx, arm, runs, bad, nlog


def flatten(d, prefix=''):
    out = {}
    for k, v in d.items():
        if k == 'path':
            continue
        if isinstance(v, dict):
            out.update(flatten(v, prefix + k + '.'))
        elif isinstance(v, list):
            for i, x in enumerate(v):
                out[f'{prefix}{k}[{i}]'] = x
        else:
            out[prefix + k] = v
    return out


def summary_check(args):
    number, runs, seed, results = args
    payload = fleet.campaign(number, runs, seed)
    path = next(Path(results).glob(f'{number}-*-summary.json'))
    saved = json.loads(path.read_text())
    n = diff = 0
    for a, b in zip(payload['summary'], saved['summary']):
        fa, fb = flatten(a), flatten(b)
        for k, v in fb.items():
            n += 1
            w = fa.get(k)
            if isinstance(v, (int, float)) and isinstance(w, (int, float)):
                if abs(v - w) > 1e-9 * max(1, abs(v)):
                    diff += 1
            elif v != w:
                diff += 1
    for a, b in zip(payload['contrasts'], saved['contrasts']):
        fa, fb = flatten(a), flatten(b)
        for k, v in fb.items():
            n += 1
            if abs(v - fa[k]) > 1e-9 * max(1, abs(v)):
                diff += 1
    return number, len(saved['summary']), n, diff


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--pinned', required=True); ap.add_argument('--results', required=True)
    ap.add_argument('--out', required=True); ap.add_argument('--seed', type=int, default=20261210)
    a = ap.parse_args()
    init(a.pinned)
    jobs = []
    for number in range(71, 79):
        runs = 50 if number == 78 else 100
        for idx, arm in enumerate(fleet.arms_for(number)):
            jobs.append((number, idx, arm, runs, a.seed))
    with ProcessPoolExecutor(initializer=init, initargs=(a.pinned,)) as ex:
        eq = list(ex.map(check_arm, jobs))
        sm = list(ex.map(summary_check, [(n, 50 if n == 78 else 100, a.seed, a.results) for n in range(71, 79)]))
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    lines = ['experiment,arm_id,policy,defense,scenario,H,B,F,episodes,mismatched_episodes,owner_window_records_logged']
    for number, idx, arm, runs, bad, nlog in eq:
        lines.append(','.join(map(str, [number, idx, *arm, runs, bad, nlog])))
    (out / 'equivalence_by_arm.csv').write_text('\n'.join(lines) + '\n')
    total_eps = sum(x[3] for x in eq); total_bad = sum(x[4] for x in eq)
    summ = dict(arms=len(eq), episodes=total_eps, mismatched_episodes=total_bad,
                owner_window_records=sum(x[5] for x in eq),
                campaign_summary_check=[dict(experiment=n, arms=k, numeric_fields=f, mismatches=d) for n, k, f, d in sm])
    (out / 'equivalence_summary.json').write_text(json.dumps(summ, indent=2) + '\n')
    print(json.dumps(summ, indent=2))
    if total_bad or any(d for *_, d in sm):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
