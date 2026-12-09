"""Gate experiments L1-L4 on the pinned Game 3 engine (B @ 59fbe09).

L1  B72 within-episode learning: prefix equality (H=20/50 vs H=100) and block means.
L2  B77 defender change: pre-switch equality and post-switch paired effects.
L3  Prospective frozen-design evaluation on held-out policy populations (prereg_L3_L4.json).
L4  Truthful-only nonstrategic disruption controls in the main fleet (prereg_L3_L4.json).

Every episode uses fleet_logged.episode, whose metrics and traces equal the pinned
fleet.episode (verify_equivalence.py). The independent unit is the seed/episode;
owner-windows are never treated as independent samples. Intervals are normal 95%
intervals across seeds (the engine's convention); p95 is nearest-rank
sorted[ceil(.95n)-1] (the engine's convention).

Usage: python3 -I run_gate_experiments.py --pinned code/pinned_B_59fbe09 --out experiment_results
"""
import argparse, csv, hashlib, json, random, sys
from concurrent.futures import ProcessPoolExecutor
from math import ceil, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
N = 10


def init(pinned):
    sys.path.insert(0, str(HERE)); sys.path.insert(0, pinned)
    global fl, fleet
    import fleet_logged as fl
    fleet = fl.bind(pinned)


# ---------------------------------------------------------------- statistics
def mstat(x):
    n = len(x)
    if n == 0:
        return dict(mean=float('nan'), sd=float('nan'), lo=float('nan'), hi=float('nan'), n=0)
    m = sum(x) / n
    sd = sqrt(sum((v - m) ** 2 for v in x) / (n - 1)) if n > 1 else 0.
    se = sd / sqrt(n)
    return dict(mean=m, sd=sd, lo=m - 1.96 * se, hi=m + 1.96 * se, n=n)


def p95(x):
    s = sorted(x); return s[ceil(.95 * len(s)) - 1]


def boot_p95_diff(a, b, n=10000, seed=6974):
    rng = random.Random(seed); idx = range(len(a)); out = []
    for _ in range(n):
        k = [rng.choice(idx) for _ in idx]
        out.append(p95([a[i] for i in k]) - p95([b[i] for i in k]))
    out.sort(); return out[int(.025 * n)], out[int(.975 * n) - 1]


def fmt(d, scale=1.):
    return {k: (v * scale if k in ('mean', 'sd', 'lo', 'hi') else v) for k, v in d.items()}


# ---------------------------------------------------------------- episode helpers
def run(arm, rep, seed, policies=None, digest=False):
    recs = []
    metrics, trace = fl.episode(arm, rep, seed, records=recs, policies=policies, state_digest=digest)
    return metrics, trace, recs


def owner_rows(recs):
    return [r for r in recs if r['kind'] == 'owner']


def window_rows(recs):
    return [r for r in recs if r['kind'] == 'window']


def block_summary(recs, lo, hi):
    """Per-seed block statistics over windows lo..hi (1-based, inclusive)."""
    o = [r for r in owner_rows(recs) if lo <= r['window'] <= hi]
    w = [r for r in window_rows(recs) if lo <= r['window'] <= hi]
    nw = hi - lo + 1
    viol = [r for r in o if r['violation']]; hon = [r for r in o if not r['violation']]
    return dict(
        violation=sum(r['violation'] for r in o) / (N * nw),
        audit_est_chosen=sum(r['audit_est_chosen'] for r in o) / (N * nw),
        audit_freq_violating=(sum(r['audited'] for r in viol) / len(viol)) if viol else float('nan'),
        audit_est_when_violating=(sum(r['audit_est_chosen'] for r in viol) / len(viol)) if viol else float('nan'),
        audit_est_when_truthful=(sum(r['audit_est_chosen'] for r in hon) / len(hon)) if hon else float('nan'),
        audit_freq_honest=(sum(r['audited'] for r in hon) / len(hon)) if hon else float('nan'),
        raw_per_window=sum(r['pos_gain'] for r in o) / nw,
        unrec_per_window=sum(r['unrecovered'] for r in o) / nw,
        recovered_per_window=sum(r['pos_gain'] - r['unrecovered'] for r in o) / nw,
        net_per_window=sum(r['gain'] - r['sanction'] for r in o) / nw,
        audits_per_window=sum(r['audits'] for r in w) / nw,
        over=sum(1 for r in o if max(r['delta1'], r['delta2']) > 0 and min(r['delta1'], r['delta2']) >= 0) / (N * nw),
        under=sum(1 for r in o if min(r['delta1'], r['delta2']) < 0 and max(r['delta1'], r['delta2']) <= 0) / (N * nw),
        mixed=sum(1 for r in o if max(r['delta1'], r['delta2']) > 0 and min(r['delta1'], r['delta2']) < 0) / (N * nw),
        unused_mwh=sum(r['unused_mwh'] for r in w),
        alarm_rate=sum(r['alarm'] for r in o) / (N * nw),
    )


def same_prefix(ra, rb, upto):
    """Exact equality of every owner/window record and learner-state digest for windows <= upto."""
    a = [r for r in ra if r['window'] <= upto]; b = [r for r in rb if r['window'] <= upto]
    if len(a) != len(b):
        return False
    for x, y in zip(a, b):
        x = dict(x); y = dict(y)
        if x.get('kind') == 'window':  # budget_after legitimately differs with H; compare learner state
            for k in ('budget_after',):
                x.pop(k, None); y.pop(k, None)
        if x != y:
            return False
    return True


# ---------------------------------------------------------------- L1
def l1_job(args):
    policy, rep, seed = args
    out = {}
    recs = {}
    for H in (20, 50, 100):
        arm = (policy, 'D2', 'stationary', H, H, 1200)
        m, t, r = run(arm, rep, seed, digest=True)
        recs[H] = r; out[H] = m
    # Learner-state digests (beliefs, Q, counts, audit estimates, monitor weights) exclude the budget,
    # which legitimately differs across horizons; budget_after is dropped from the comparison.
    eq20 = same_prefix(recs[20], recs[100], 20)
    eq50 = same_prefix(recs[50], recs[100], 50)
    blocks = {f'{lo}-{hi}': block_summary(recs[100], lo, hi) for lo, hi in ((1, 20), (21, 50), (51, 100))}
    whole = {H: dict(violation=out[H][3] / (N * H), auditBel=out[H][16] / (N * H)) for H in out}
    return policy, rep, eq20, eq50, blocks, whole


# ---------------------------------------------------------------- L2
def l2_job(args):
    policy, rep, seed = args
    recs = {}; met = {}
    for s in ('stationary', 'defense-switch'):
        m, t, r = run((policy, 'D0', s, 50, 50, 1200), rep, seed, digest=True)
        recs[s] = r; met[s] = m
    # Pre-switch: windows 1..25 must be identical including learner-state digests.
    pa = [r for r in recs['stationary'] if r['window'] <= 25]
    pb = [r for r in recs['defense-switch'] if r['window'] <= 25]
    pre_equal = pa == pb
    post = {s: block_summary(recs[s], 26, 50) for s in recs}
    pre = {s: block_summary(recs[s], 1, 25) for s in recs}
    whole = {s: dict(violation=met[s][3] / (N * 50), raw=met[s][0], unrec=met[s][1]) for s in met}
    return policy, rep, pre_equal, pre, post, whole


# ---------------------------------------------------------------- L3
MIX5 = tuple(['belief', 'q', 'over', 'under', 'random'][i % 5] for i in range(N))
POPS = {'MIX5': MIX5, 'UNDER': ('under',) * N, 'OVER': ('over',) * N}


def l3_job(args):
    pop, design, rep, seed = args
    policies = POPS[pop]
    arm = (policies[0], design, 'stationary', 50, 50, 1200)
    m, t, r = run(arm, rep, seed, policies=policies)
    o = owner_rows(r)
    by_class = {}
    for cls in sorted(set(policies)):
        oc = [x for x in o if x['policy'] == cls]
        by_class[cls] = dict(violation=sum(x['violation'] for x in oc) / len(oc), unrecovered=sum(x['unrecovered'] for x in oc))
    return pop, design, rep, dict(violation=m[3] / (N * 50), raw=m[0], unrec=m[1], net=m[2], audits=m[4],
                                   honest_alarms=m[5], honest=m[6], unused=m[7], surplus=m[9]), by_class


# ---------------------------------------------------------------- L4
def l4_job(args):
    scen, design, rep, seed = args
    arm = ('truth', design, scen, 50, 50, 1200)
    m, t, r = run(arm, rep, seed)
    w = window_rows(r); o = owner_rows(r)
    assert m[3] == 0 and m[0] == 0 and m[1] == 0, 'truth must have zero violations/exposure'
    assert all(x['violation'] == 0 for x in o)
    assert abs(m[7]) < 1e-9, 'truthful clearing leaves no unused feasible export'
    assert m[4] == 50 and m[15] == 50, 'budget spent exactly; all audits compliant'
    return scen, design, rep, dict(delivered=sum(x['delivered_mwh'] for x in w), feasible=sum(x['feasible_mwh'] for x in w),
                                   capability=sum(x['capability_mwh'] for x in w), unused=m[7], violations=m[3],
                                   exposure=m[1], audits=m[4], compliant_audits=m[15],
                                   alarm_rate=m[5] / m[6], derated_windows=sum(x['derated'] for x in w),
                                   alarms_second_half=sum(x['alarms'] for x in w if x['window'] > 25) / (N * 25),
                                   alarms_first_half=sum(x['alarms'] for x in w if x['window'] <= 25) / (N * 25))


def write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    keys = list(rows[0].keys())
    with open(path, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); w.writerows(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--pinned', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--prereg', default=str(HERE / 'prereg_L3_L4.json'))
    ap.add_argument('--only', default='L1,L2,L3,L4')
    a = ap.parse_args()
    init(a.pinned)
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    prereg_hash = hashlib.sha256(Path(a.prereg).read_bytes()).hexdigest()
    pre = json.loads(Path(a.prereg).read_text())
    todo = a.only.split(',')
    results = {}
    with ProcessPoolExecutor(initializer=init, initargs=(a.pinned,)) as ex:
        # ---------------- L1
        if 'L1' in todo:
            seed = 20261210
            res = list(ex.map(l1_job, [(p, rep, seed) for p in ('belief', 'q', 'fixed') for rep in range(100)]))
            rows = []; summ = {}
            for p in ('belief', 'q', 'fixed'):
                R = [x for x in res if x[0] == p]
                eq20 = sum(x[2] for x in R); eq50 = sum(x[3] for x in R)
                blk = {}
                for b in ('1-20', '21-50', '51-100'):
                    blk[b] = {k: mstat([x[4][b][k] for x in R]) for k in R[0][4][b] if all(x[4][b][k] == x[4][b][k] for x in R)}
                    nan_keys = [k for k in R[0][4][b] if not all(x[4][b][k] == x[4][b][k] for x in R)]
                    for k in nan_keys:
                        vals = [x[4][b][k] for x in R if x[4][b][k] == x[4][b][k]]
                        blk[b][k] = dict(mstat(vals), note=f'{len(vals)} seeds with defined value')
                diffs = {k: mstat([x[4]['51-100'][k] - x[4]['1-20'][k] for x in R]) for k in ('violation', 'audit_est_chosen', 'unrec_per_window', 'raw_per_window')}
                whole = {H: dict(violation=sum(x[5][H]['violation'] for x in R) / 100, auditBel=sum(x[5][H]['auditBel'] for x in R) / 100) for H in (20, 50, 100)}
                summ[p] = dict(prefix_equal_H20=f'{eq20}/100', prefix_equal_H50=f'{eq50}/100', blocks=blk,
                               diff_last_minus_first_block=diffs, whole_episode_means=whole)
                for x in R:
                    for b, d in x[4].items():
                        rows.append(dict(policy=p, seed_rep=x[1], block=b, **d))
            write_csv(out / 'L1_B72_blocks_by_seed.csv', rows)
            results['L1'] = summ
        # ---------------- L2
        if 'L2' in todo:
            seed = 20261210
            pols = ('fixed', 'belief', 'q', 'over', 'under')
            res = list(ex.map(l2_job, [(p, rep, seed) for p in pols for rep in range(100)]))
            rows = []; summ = {}
            keys = ('violation', 'raw_per_window', 'unrec_per_window', 'recovered_per_window', 'net_per_window',
                    'audits_per_window', 'over', 'under', 'mixed', 'audit_freq_violating', 'unused_mwh')
            for p in pols:
                R = [x for x in res if x[0] == p]
                pre_eq = sum(x[2] for x in R)
                d = {}
                for k in keys:
                    vals = [x[4]['defense-switch'][k] - x[4]['stationary'][k] for x in R
                            if x[4]['defense-switch'][k] == x[4]['defense-switch'][k] and x[4]['stationary'][k] == x[4]['stationary'][k]]
                    d[k] = mstat(vals) if len(vals) > 1 else dict(mean=float('nan'), n=len(vals))
                levels = {s: {k: mstat([x[4][s][k] for x in R if x[4][s][k] == x[4][s][k]]) for k in keys} for s in ('stationary', 'defense-switch')}
                whole = {s: dict(violation=sum(x[5][s]['violation'] for x in R) / 100, raw=sum(x[5][s]['raw'] for x in R) / 100,
                                 unrec=sum(x[5][s]['unrec'] for x in R) / 100) for s in ('stationary', 'defense-switch')}
                summ[p] = dict(pre_switch_identical=f'{pre_eq}/100', post_switch_levels=levels,
                               post_switch_diff_switch_minus_D0=d, whole_episode_means=whole)
                for x in R:
                    for s in ('stationary', 'defense-switch'):
                        rows.append(dict(policy=p, seed_rep=x[1], arm=s, pre_identical=int(x[2]),
                                         **{f'post_{k}': v for k, v in x[4][s].items()},
                                         **{f'pre_{k}': v for k, v in x[3][s].items()}))
            write_csv(out / 'L2_B77_pre_post_by_seed.csv', rows)
            results['L2'] = summ
        # ---------------- L3
        if 'L3' in todo:
            c = pre['L3']; seed = c['seed']; designs = c['designs']
            res = list(ex.map(l3_job, [(pop, d, rep, seed) for pop in POPS for d in designs for rep in range(c['replications'])]))
            rows = []; summ = {}
            for pop in POPS:
                S = {d: sorted([x for x in res if x[0] == pop and x[1] == d], key=lambda x: x[2]) for d in designs}
                arm = {}
                for d in designs:
                    v = [x[3] for x in S[d]]
                    arm[d] = dict(violation=mstat([y['violation'] for y in v]), raw=mstat([y['raw'] for y in v]),
                                  unrecovered=mstat([y['unrec'] for y in v]), p95=p95([y['unrec'] for y in v]),
                                  audits=mstat([y['audits'] for y in v]),
                                  honest_alarm_pooled=sum(y['honest_alarms'] for y in v) / max(1, sum(y['honest'] for y in v)),
                                  unused=mstat([y['unused'] for y in v]), net=mstat([y['net'] for y in v]),
                                  by_class={cls: dict(violation=mstat([x[4][cls]['violation'] for x in S[d]]),
                                                      unrecovered=mstat([x[4][cls]['unrecovered'] for x in S[d]])) for cls in S[d][0][4]})
                comps = {}
                for a_, b_ in (('D2', 'D0'), ('omnibus-risk', 'D2'), ('omnibus-risk', 'D0')):
                    ua = [x[3]['unrec'] for x in S[a_]]; ub = [x[3]['unrec'] for x in S[b_]]
                    saving = mstat([y - x for x, y in zip(ua, ub)])  # positive = a_ lower exposure than b_
                    lo, hi = boot_p95_diff(ub, ua)
                    verdict = 'transfers' if saving['lo'] > 0 else 'fails' if saving['hi'] < 0 else 'not established'
                    comps[f'{a_} vs {b_}'] = dict(mean_exposure_saving=saving,
                                                  pct_saving=100 * saving['mean'] / (sum(ub) / len(ub)),
                                                  p95_saving=p95(ub) - p95(ua), p95_saving_boot95=[lo, hi],
                                                  violation_diff_pp=fmt(mstat([100 * (x[3]['violation'] - y[3]['violation']) for x, y in zip(S[a_], S[b_])])),
                                                  unused_diff_mwh=mstat([x[3]['unused'] - y[3]['unused'] for x, y in zip(S[a_], S[b_])]),
                                                  verdict_mean_exposure=verdict)
                summ[pop] = dict(policies=list(POPS[pop]), arms=arm, comparisons=comps)
                for d in designs:
                    for x in S[d]:
                        rows.append(dict(population=pop, design=d, seed_rep=x[2], **x[3]))
            write_csv(out / 'L3_frozen_design_by_seed.csv', rows)
            results['L3'] = dict(prereg_sha256=prereg_hash, seed=seed, results=summ)
        # ---------------- L4
        if 'L4' in todo:
            c = pre['L4']; seed = c['seed']; scen = list(c['scenarios'].keys())
            res = list(ex.map(l4_job, [(s, d, rep, seed) for s in scen for d in c['designs'] for rep in range(c['replications'])]))
            rows = []; summ = {}
            get = lambda s, d: sorted([x for x in res if x[0] == s and x[1] == d], key=lambda x: x[2])
            for s in scen:
                summ[s] = {}
                for d in c['designs']:
                    v = [x[3] for x in get(s, d)]; nom = [x[3] for x in get('stationary', d)]
                    short = [n_['delivered'] - y['delivered'] for n_, y in zip(nom, v)]
                    summ[s][d] = dict(delivered=mstat([y['delivered'] for y in v]), feasible=mstat([y['feasible'] for y in v]),
                                      shortfall_vs_nominal=dict(mstat(short), p95=p95(short)),
                                      unused_max=max(abs(y['unused']) for y in v), violations=sum(y['violations'] for y in v),
                                      exposure=sum(y['exposure'] for y in v), audits=mstat([y['audits'] for y in v]),
                                      alarm_rate=mstat([y['alarm_rate'] for y in v]),
                                      alarm_first_half=mstat([y['alarms_first_half'] for y in v]),
                                      alarm_second_half=mstat([y['alarms_second_half'] for y in v]),
                                      derated_windows=mstat([y['derated_windows'] for y in v]))
                # identical physical response under D0 and D2
                a0 = [x[3]['delivered'] for x in get(s, 'D0')]; a2 = [x[3]['delivered'] for x in get(s, 'D2')]
                summ[s]['physical_identical_D0_D2'] = a0 == a2
                for d in c['designs']:
                    for x in get(s, d):
                        rows.append(dict(scenario=s, design=d, seed_rep=x[2], **x[3]))
            write_csv(out / 'L4_truth_disruption_by_seed.csv', rows)
            results['L4'] = dict(prereg_sha256=prereg_hash, seed=seed, results=summ)
    (out / 'gate_experiments_summary.json').write_text(json.dumps(results, indent=1, default=float) + '\n')
    print('wrote', out / 'gate_experiments_summary.json')


if __name__ == '__main__':
    main()
