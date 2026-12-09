"""Recompute every Game 3 (B71-78) number printed in the canonical report (and the extended-report Appendix C SD table) from seed-level episodes.

Each episode is rerun with the pinned engine (B @ 59fbe09, seed 20261210, 100 runs; 50 for B78).
Printed values are compared after half-up rounding at the printed precision. Also checks
B55 table values from the committed analysis JSON and the B78 mixture break-even formula.

Usage: python3 -I recompute_fleet_claims.py --pinned code/pinned_B_59fbe09 \
         --b55 <course_final>/results/B_exp55/analysis_default_H168_T4.json --out <dir>
"""
import argparse, csv, json, sys
from concurrent.futures import ProcessPoolExecutor
from decimal import Decimal, ROUND_HALF_UP
from math import ceil, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
SEED = 20261210


def init(pinned):
    sys.path.insert(0, pinned)
    global fleet
    import fleet


def ep(args):
    number, idx, rep = args
    arm = fleet.arms_for(number)[idx]
    m, _ = fleet.episode(arm, rep, SEED)
    return number, idx, rep, m


def rnd(x, nd=0):
    return float(Decimal(repr(float(x))).quantize(Decimal(1).scaleb(-nd), rounding=ROUND_HALF_UP))


def stats(x):
    n = len(x); m = sum(x) / n; sd = sqrt(sum((v - m) ** 2 for v in x) / (n - 1)); se = sd / sqrt(n)
    return m, sd, m - 1.96 * se, m + 1.96 * se


def p95(x):
    s = sorted(x); return s[ceil(.95 * len(s)) - 1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--pinned', required=True); ap.add_argument('--b55', required=True); ap.add_argument('--out', required=True)
    a = ap.parse_args()
    init(a.pinned)
    jobs = []
    for n in (71, 72, 74, 76, 77, 78):
        runs = 50 if n == 78 else 100
        for i, _ in enumerate(fleet.arms_for(n)):
            jobs += [(n, i, r) for r in range(runs)]
    with ProcessPoolExecutor(initializer=init, initargs=(a.pinned,)) as ex:
        res = list(ex.map(ep, jobs, chunksize=50))
    E = {}
    for n, i, r, m in res:
        E.setdefault((n, i), []).append((r, m))
    for k in E:
        E[k].sort()

    def arm(n, policy=None, defense=None, scenario=None, H=None, B=None):
        for i, x in enumerate(fleet.arms_for(n)):
            if (policy is None or x[0] == policy) and (defense is None or x[1] == defense) and (scenario is None or x[2] == scenario) \
                    and (H is None or x[3] == H) and (B is None or x[4] == B):
                return [m for _, m in E[(n, i)]]
        raise KeyError((n, policy, defense, scenario, H, B))
    col = dict(raw=0, unrec=1, net=2, viol=3, audits=4, fa=5, honest=6, unused=7, surplus=9)
    mean = lambda ms, c: sum(m[col[c]] for m in ms) / len(ms)
    viol = lambda ms, H=50: 100 * sum(m[3] for m in ms) / (len(ms) * 10 * H)
    far = lambda ms: 100 * sum(m[5] for m in ms) / sum(m[6] for m in ms)
    rows = []

    def chk(cid, sec, claim, printed, value, nd, units, src, scale=1.):
        v = value * scale
        ok = rnd(v, nd) == float(str(printed).replace(',', ''))
        rows.append(dict(claim_id=cid, section=sec, claim=claim, printed=printed, recomputed_unrounded=repr(v),
                         recomputed_rounded=f'{rnd(v, nd):,.{nd}f}', status='pass' if ok else 'FAIL', units=units, source=src))

    # ---- B71 (D0, budget 50)
    S = 'B@59fbe09 fleet.episode reruns, seed 20261210'
    r71, b71, n71 = arm(71, 'random', B=50), arm(71, 'belief', B=50), arm(71, 'nash0', B=50)
    chk('e12', 'e', 'B71 no-audit Nash benchmark unused feasible export (MWh/episode)', '355', mean(arm(71, 'nash0', B=0), 'unused'), 0, 'MWh/episode', S)
    chk('q1a', 'h(new)', 'B71 random violation rate (%)', '89.14', viol(r71), 2, '%', S)
    chk('q1b', 'h(new)', 'B71 belief violation rate (%)', '49.03', viol(b71), 2, '%', S)
    chk('q1c', 'h(new)', 'B71 random exposure ($/episode)', '24317', mean(r71, 'unrec'), 0, '$/episode', S)
    chk('q1d', 'h(new)', 'B71 belief exposure ($/episode)', '32082', mean(b71, 'unrec'), 0, '$/episode', S)
    chk('q1e', 'h(new)', 'B71 random unused feasible export (MWh/episode)', '127.21', mean(r71, 'unused'), 2, 'MWh/episode', S)
    chk('q1f', 'h(new)', 'B71 belief unused feasible export (MWh/episode)', '41.51', mean(b71, 'unused'), 2, 'MWh/episode', S)
    # ---- B72
    for p, vals in (('belief', ('73.83', '41.72', '26.13')), ('q', ('23.02', '26.60', '26.59'))):
        for H, pv in zip((20, 50, 100), vals):
            chk(f'e13-{p}{H}', 'e', f'B72 {p} mean violation at H={H} (%)', pv, viol(arm(72, p, H=H), H), 2, '%', S)
    chk('e13-fixed', 'e', 'B72 fixed violation (%)', '100', viol(arm(72, 'fixed', H=50)), 0, '%', S)
    # ---- B74 table and text
    sc = ('nominal', 'stationary', 'shift', 'noise', 'rare', 'holdout')
    printed = {'stationary': ('32.08', '26.67', '26.28', '34.00', '37.30', '30.75'), 'shift': ('39.91', '36.51', '36.56', '41.55', '43.27', '40.16'),
               'noise': ('32.03', '28.38', '27.76', '34.00', '36.96', '34.58'), 'rare': ('36.12', '31.08', '30.69', '38.24', '41.02', '35.51'),
               'holdout': ('13.85', '9.56', '9.55', '15.94', '19.96', '14.35')}
    for s in sc[1:]:
        for d, pv in zip(('D0', 'D1', 'D2', 'D3'), printed[s][:4]):
            chk(f'g-B74-{s}-{d}', 'g', f'B74 {s} {d} mean exposure (k$)', pv, mean(arm(74, defense=d, scenario=s), 'unrec') / 1000, 2, 'k$/episode', S)
        for d, pv in zip(('D0', 'D2'), printed[s][4:]):
            chk(f'g-B74-{s}-{d}-p95', 'g', f'B74 {s} {d} p95 exposure (k$)', pv, p95([m[1] for m in arm(74, defense=d, scenario=s)]) / 1000, 2, 'k$/episode', S)
    for d, pv in zip(('D0', 'D1', 'D2', 'D3'), ('0.462', '0.396', '0.416', '0.458')):
        chk(f'g-B74-fa-{d}', 'g', f'B74 nominal per-owner false-alarm rate {d} (%)', pv, far(arm(74, defense=d, scenario='nominal')), 3, '%', S)
        chk(f'g-B74-nominal-{d}', 'g', f'B74 nominal {d} exposure', '0', mean(arm(74, defense=d, scenario='nominal'), 'unrec'), 0, '$', S)
    d0, d2 = [m[1] for m in arm(74, defense='D0', scenario='stationary')], [m[1] for m in arm(74, defense='D2', scenario='stationary')]
    sv = stats([x - y for x, y in zip(d0, d2)])
    chk('g-B74-sav', 'g', 'B74 stationary paired saving D0-D2 ($)', '5804', sv[0], 0, '$/episode', S)
    chk('g-B74-sav-lo', 'g', 'B74 stationary paired saving lower 95% ($)', '5085', sv[2], 0, '$/episode', S)
    chk('g-B74-sav-hi', 'g', 'B74 stationary paired saving upper 95% ($)', '6523', sv[3], 0, '$/episode', S)
    chk('g-B74-pct', 'g', 'B74 stationary mean reduction (%)', '18.1', 100 * (sum(d0) - sum(d2)) / sum(d0), 1, '%', S)
    chk('g-B74-p95pct', 'g', 'B74 stationary p95 reduction (%)', '17.6', 100 * (p95(d0) - p95(d2)) / p95(d0), 1, '%', S)
    chk('g-B74-sd0', 'g', 'B74 stationary episode SD D0 ($)', '3192', stats(d0)[1], 0, '$', S + ' (direct SD, report recovered it from interval)')
    chk('g-B74-sd2', 'g', 'B74 stationary episode SD D2 ($)', '2648', stats(d2)[1], 0, '$', S + ' (direct SD)')
    chk('g-B74-noiseFA-D0', 'g', 'B74 noise honest-owner alarm frequency D0 (%)', '19.0', far(arm(74, defense='D0', scenario='noise')), 1, '%', S)
    chk('g-B74-noiseFA-D2', 'g', 'B74 noise honest-owner alarm frequency D2 (%)', '14.0', far(arm(74, defense='D2', scenario='noise')), 1, '%', S)
    chk('g-B74-unused-D0', 'g', 'B74 stationary unused feasible export D0 (MWh)', '41.51', mean(arm(74, defense='D0', scenario='stationary'), 'unused'), 2, 'MWh/episode', S)
    chk('g-B74-unused-D2', 'g', 'B74 stationary unused feasible export D2 (MWh)', '36.86', mean(arm(74, defense='D2', scenario='stationary'), 'unused'), 2, 'MWh/episode', S)
    for s in sc[1:]:
        a0, a2 = [m[1] for m in arm(74, defense='D0', scenario=s)], [m[1] for m in arm(74, defense='D2', scenario=s)]
        st = stats([x - y for x, y in zip(a0, a2)])
        rows.append(dict(claim_id=f'g-B74-fig-{s}', section='g (Fig.1)', claim=f'B74 {s} paired D0-D2 saving [95% normal]', printed='figure',
                         recomputed_unrounded=repr(st[0]), recomputed_rounded=f'{st[0]:,.0f} [{st[2]:,.0f}, {st[3]:,.0f}]; mean red. {100*(sum(a0)-sum(a2))/sum(a0):.1f}%, p95 red. {100*(p95(a0)-p95(a2))/p95(a0):.1f}%',
                         status='info', units='$/episode', source=S))
    # ---- extended-report Appendix C table: episode SDs and paired D0-D2 95% intervals (k$), derived there from stored intervals
    appc = {'stationary': ('3.19', '2.65', '5.09', '6.52'), 'shift': ('2.32', '2.40', '2.74', '3.96'), 'noise': ('3.23', '3.34', '3.49', '5.05'),
            'rare': ('2.80', '2.63', '4.74', '6.11'), 'holdout': ('3.79', '3.16', '3.66', '4.93')}
    for s, (p0, p2, plo, phi) in appc.items():
        a0, a2 = [m[1] for m in arm(74, defense='D0', scenario=s)], [m[1] for m in arm(74, defense='D2', scenario=s)]
        st = stats([x - y for x, y in zip(a0, a2)])
        chk(f'appC-{s}-sd0', 'appendix C', f'B74 {s} episode SD D0 (k$)', p0, stats(a0)[1] / 1000, 2, 'k$', S + ' (direct SD)')
        chk(f'appC-{s}-sd2', 'appendix C', f'B74 {s} episode SD D2 (k$)', p2, stats(a2)[1] / 1000, 2, 'k$', S + ' (direct SD)')
        chk(f'appC-{s}-lo', 'appendix C', f'B74 {s} paired D2 saving, lower 95% (k$)', plo, st[2] / 1000, 2, 'k$', S)
        chk(f'appC-{s}-hi', 'appendix C', f'B74 {s} paired D2 saving, upper 95% (k$)', phi, st[3] / 1000, 2, 'k$', S)
    # ---- B76 (budget 100)
    for d, pm, pp in (('uniform', '2164', '4058'), ('D0', '2072', '3491'), ('omnibus-risk', '1431', '2271'), ('D1', '1521', '2257'), ('D2', '1517', '2262'), ('D3', '1976', '3890')):
        ms = arm(76, defense=d)
        chk(f'g-B76-{d}', 'g', f'B76 {d} mean exposure ($)', pm, mean(ms, 'unrec'), 0, '$/episode', S)
        chk(f'g-B76-{d}-p95', 'g', f'B76 {d} p95 exposure ($)', pp, p95([m[1] for m in ms]), 0, '$/episode', S)
    u, o = [m[1] for m in arm(76, defense='uniform')], [m[1] for m in arm(76, defense='omnibus-risk')]
    st = stats([x - y for x, y in zip(u, o)])
    chk('g-B76-pair', 'g', 'B76 omnibus vs uniform paired improvement ($)', '732', st[0], 0, '$', S)
    chk('g-B76-pair-lo', 'g', 'B76 paired improvement lower ($)', '559', st[2], 0, '$', S)
    chk('g-B76-pair-hi', 'g', 'B76 paired improvement upper ($)', '905', st[3], 0, '$', S)
    o2 = stats([x - y for x, y in zip([m[1] for m in arm(76, defense='D2')], o)])
    rows.append(dict(claim_id='g-B76-omni-vs-D2', section='g (support)', claim='B76 D2 minus omnibus paired exposure [95%]', printed='(not printed; supports "no superiority" sentence)',
                     recomputed_unrounded=repr(o2[0]), recomputed_rounded=f'{o2[0]:,.0f} [{o2[2]:,.0f}, {o2[3]:,.0f}]', status='info', units='$', source=S))
    # ---- B77
    for p, s, cid, pv, c in (('belief', 'stationary', 'f14a', '32082', 'unrec'), ('belief', 'defense-switch', 'f14b', '29471', 'unrec'),
                             ('q', 'stationary', 'f14c', '13847', 'unrec'), ('q', 'defense-switch', 'f14d', '11973', 'unrec'),
                             ('fixed', 'stationary', 'f14e', '41303', 'unrec')):
        chk(cid, 'f', f'B77 {p} {s} exposure ($)', pv, mean(arm(77, p, scenario=s), c), 0, '$/episode', S)
    chk('f15a', 'f', 'B77 belief violation D0 (%)', '49.0', viol(arm(77, 'belief', scenario='stationary')), 1, '%', S)
    chk('f15b', 'f', 'B77 belief violation switch (%)', '45.5', viol(arm(77, 'belief', scenario='defense-switch')), 1, '%', S)
    chk('f15c', 'f(new)', 'B77 belief raw gain D0 ($)', '35929', mean(arm(77, 'belief', scenario='stationary'), 'raw'), 0, '$/episode', S)
    chk('f15d', 'f(new)', 'B77 belief raw gain switch ($)', '33528', mean(arm(77, 'belief', scenario='defense-switch'), 'raw'), 0, '$/episode', S)
    chk('f15e', 'f(new)', 'B77 q violation D0 (%)', '31.98', viol(arm(77, 'q', scenario='stationary')), 2, '%', S)
    chk('f15f', 'f(new)', 'B77 q violation switch (%)', '30.19', viol(arm(77, 'q', scenario='defense-switch')), 2, '%', S)
    # ---- B78 (50 runs, budget 50)
    D2n, D2s = arm(78, defense='D2', scenario='nominal', B=50), arm(78, defense='D2', scenario='stationary', B=50)
    On, Os = arm(78, defense='optional-economic', scenario='nominal', B=50), arm(78, defense='optional-economic', scenario='stationary', B=50)
    chk('g17a', 'g', 'B78 optional nominal audits', '35.16', mean(On, 'audits'), 2, 'audits/episode', S + ' (50 runs)')
    chk('g17b', 'g', 'B78 D2 nominal audits', '50', mean(D2n, 'audits'), 0, 'audits/episode', S)
    chk('g17c', 'g', 'B78 optional stationary audits', '44.12', mean(Os, 'audits'), 2, 'audits/episode', S)
    chk('g17d', 'g', 'B78 optional stationary exposure ($)', '29965', mean(Os, 'unrec'), 0, '$/episode', S)
    chk('g17e', 'g', 'B78 D2 stationary exposure ($)', '26645', mean(D2s, 'unrec'), 0, '$/episode', S)
    chk('g17f', 'g', 'B78 D2 stationary p95 ($)', '31959', p95([m[1] for m in D2s]), 0, '$/episode', S)
    chk('g17g', 'g', 'B78 optional stationary p95 ($)', '36230', p95([m[1] for m in Os]), 0, '$/episode', S)
    dE = mean(Os, 'unrec') - mean(D2s, 'unrec'); dAn = mean(D2n, 'audits') - mean(On, 'audits'); dAs = mean(D2s, 'audits') - mean(Os, 'audits')
    chk('g18a', 'g', 'B78 formula exposure coefficient', '3320.29', dE, 2, '$', S)
    chk('g18b', 'g', 'B78 formula nominal audits saved', '14.84', dAn, 2, 'audits', S)
    chk('g18c', 'g', 'B78 formula contested audits saved', '5.88', dAs, 2, 'audits', S)
    chk('g18d', 'g', 'B78 break-even audit cost at p=.1 ($/audit)', '23.81', .1 * dE / (dAn * .9 + dAs * .1), 2, '$/audit', S)
    chk('g18e', 'g', 'B78 nominal exposure D2 and optional', '0', mean(D2n, 'unrec') + mean(On, 'unrec'), 0, '$', S)
    for p in (.05, .25, .5, 1.0):
        be = p * dE / (dAn * (1 - p) + dAs * p)
        rows.append(dict(claim_id=f'g18-be-{p}', section='g (sensitivity)', claim=f'B78 break-even audit cost at p={p}', printed='(sensitivity)', recomputed_unrounded=repr(be),
                         recomputed_rounded=f'{be:,.2f}', status='info', units='$/audit', source=S))
    # ---- B55 table (committed analysis JSON; course package rerun byte-identical per gate log)
    j = json.loads(Path(a.b55).read_text())['per_week']
    for name, key, vals in (('Aggregate only', 'aggregate', ('5.03', '5.00', '5.03')), ('+ Endpoint SOC', 'agg+end SOC', ('5.00', '10.68', '10.66')),
                            ('+ Full SOC path', 'agg+full SOC', ('4.95', '19.74', '19.68')), ('Component meters', 'components', ('4.97', '21.59', '21.57'))):
        for fld, pv in zip(('null_mc', 'power', 'power_mc'), vals):
            chk(f'g-B55-{key}-{fld}', 'g', f'B55 {name} {fld} (%)', pv, 100 * j[key][fld]['mean'], 2, '%', 'B55 analysis_default_H168_T4.json (course_final/results/B_exp55)')
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    with open(out / 'fleet_and_B55_claims_recomputed.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    bad = [r for r in rows if r['status'] == 'FAIL']
    print(f"{len([r for r in rows if r['status']=='pass'])} pass, {len(bad)} FAIL, {len([r for r in rows if r['status']=='info'])} info")
    for r in bad:
        print('FAIL', r['claim_id'], r['claim'], 'printed', r['printed'], 'recomputed', r['recomputed_unrounded'])


if __name__ == '__main__':
    main()
