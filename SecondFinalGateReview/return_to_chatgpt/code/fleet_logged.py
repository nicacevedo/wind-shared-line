"""Instrumented copy of B's fleet episode (Game 3) for per-owner action logging.

Source: subhamsaha1997/wargame @ 59fbe095119364b793e1398a83d5b1603a4d66af,
simulation/multi-generator/fleet.py, function `episode`. The body below is the
original statement order, unchanged, with three additions:

1. Optional logging (`records` list). Logging only reads variables that the original
   code already computed; it never calls the random stream `r`, so outcomes are
   identical. `verify_equivalence.py` checks metrics and traces against the
   original `fleet.episode` for every arm of campaigns 71-78 and every seed.
2. Optional heterogeneous populations: `policy` may be a tuple of N policy names
   (one per owner) drawn from the existing library (truth, random, fixed, nash0,
   belief, q, over, under). A single string reproduces the original exactly.
3. Optional scenario 'random-derate' (gate extension L4, NOT in the original
   engine): each window is independently derated to K=90 MW (the same derated
   level as the original 'shift' scenario) with probability `derate_p`, with
   margins unchanged. The derating indicator comes from a SEPARATE xorshift
   stream, so the common exogenous stream `r` (weather, capabilities, noise,
   audit tie-breaks) stays identical to the nominal arm.

Model recap (Game 3): ten owners report two-interval capabilities l=w+delta,
delta in {-5,0,5}^2 MW; proportional clearing with capacity K; the monitor
commits to a defense D0..D3 and spends a hard audit budget (paced, at most 3
audits per window); an audit reveals the truth and a verified violation pays the
fine plus recovers its positive gain. Owners observe only their own outcomes.
"""
import hashlib
import sys
from math import ceil, cos, floor, hypot, log, pi as PI, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _import_fleet(fleet_dir):
    sys.path.insert(0, str(fleet_dir))
    import fleet  # noqa: E402  (pinned B @ 59fbe09)
    from random_stream import RNG, argmax, mean, total  # noqa: E402
    return fleet, RNG, argmax, mean, total


def bind(fleet_dir):
    """Import the pinned engine helpers (gain, export, audit_selection, ...)."""
    global fleet, RNG, argmax, mean, total, A, GRID, G, N, SD, ALPHA
    fleet, RNG, argmax, mean, total = _import_fleet(fleet_dir)
    A, GRID, G, N, SD, ALPHA = fleet.A, fleet.GRID, fleet.G, fleet.N, fleet.SD, fleet.ALPHA
    return fleet


def episode(arm, rep, seed, records=None, policies=None, derate_p=0.1, derate_K=90, state_digest=False):
    """Run one Game 3 episode. Returns (metrics, trace) exactly as fleet.episode.

    arm = (policy, design, scenario, H, B, F) as in fleet.arms_for.
    policies: optional tuple of N per-owner policy names (overrides arm[0] per owner).
    records: optional list; receives one dict per owner-window (kind='owner') and one
         per window (kind='window'). Logging consumes no random numbers.
    """
    gain, export, gain_bound, audit_selection, clip = fleet.gain, fleet.export, fleet.gain_bound, fleet.audit_selection, fleet.clip
    policy, design, scenario, H, B, F = arm
    pol = tuple(policies) if policies is not None else (policy,) * N
    assert len(pol) == N
    r = RNG(seed + (rep + 1) * 2654435761)
    rd = RNG((seed ^ 0x9E3779B9) + (rep + 1) * 40503) if scenario == 'random-derate' else None
    budget = B; metrics = [0.0] * 19; trace = []; prev = [0] * N
    beliefs = [[[1 / G] * G for _ in range(2)] for _ in range(N)]
    Q = [[[0.0] * len(A) for _ in range(4)] for _ in range(N)]
    counts = [[[0] * len(A) for _ in range(4)] for _ in range(N)]
    prob = [[B / (N * H)] * len(A) for _ in range(N)]
    learned = [[1., 1.] for _ in range(N)]; den = [[1., 1.] for _ in range(N)]
    avail = [(0, 1, 2, 3) if p == 'over' else (0, 4, 5, 6) if p == 'under' else tuple(range(len(A))) for p in pol]

    def normal():
        return sqrt(-2 * log(max(1e-15, r()))) * cos(2 * PI * r())
    for k in range(H):
        weather = [r(), r()]; u = [[r() for _ in range(5)] for _ in range(N)]
        noise = [[normal(), normal()] for _ in range(N)]; pace = r(); mix = r()
        order = [r() for _ in range(N)]; tie = [r() for _ in range(N)]
        defense = 'D2' if scenario == 'defense-switch' and k >= H // 2 else design
        changed = scenario == 'shift' and k >= H // 2; rare = scenario == 'rare' and k == H // 2
        derated = rd is not None and rd() < derate_p  # separate stream; r untouched
        K = 65 if rare else 90 if changed else derate_K if derated else 125
        M = (-15, 55) if changed else (100, 80) if rare else (50, -15)
        actualSD = 10 if scenario == 'noise' and k >= H // 2 else SD
        q = [[10 + 5 * (i % 3) + 5 * (v[t] < .25 + .5 * weather[t]) for t in range(2)] for i, v in enumerate(u)]
        hon = [total([v[t] for v in q]) for t in range(2)]
        target = min(3, budget / (H - k)); low = floor(target); frac = target - low; slots = low + (pace < frac); coverage = target / N
        optional = defense.startswith('optional-')
        loose = 5 * (abs(M[0]) + abs(M[1])); gmax = gain_bound(K, M)
        assert gmax <= loose + 1e-8
        need = gmax / (gmax + F)
        rho = clip(max(.1, (need + 1e-6) / coverage) if coverage else 1, 0, 1) if defense == 'D3' else 1 if defense in ('uniform', 'weighted-uniform') else .1
        cert = defense == 'D3' and coverage * rho > need + 1e-12
        weights = []
        for i in range(N):
            a, b = [learned[i][t] / den[i][t] for t in range(2)]
            w = a / (a + b) if defense in ('D2', 'D3') else abs(M[0]) / (abs(M[0]) + abs(M[1]))
            weights.append(clip(w, .36 if defense == 'D3' else .15, .64 if defense == 'D3' else .85))
        st = [int(v[0] >= 20) + 2 * int(v[1] >= 20) for v in q]
        chosen = []
        for i, v in enumerate(q):
            p_i = pol[i]; available = avail[i]
            if p_i == 'truth': j = 0
            elif p_i == 'random': j = int(u[i][2] * len(A))
            elif p_i == 'fixed': j = 3
            elif p_i == 'nash0': j = 7
            elif p_i == 'q': j = int(u[i][3] * len(A)) if u[i][2] < .12 else argmax(Q[i][st[i]])
            elif u[i][2] < .08: j = available[int(u[i][3] * len(available))]
            else:
                eg = [[0., 0., 0.] for _ in range(2)]
                for t in range(2):
                    for h, p in enumerate(beliefs[i][t]):
                        if p:
                            eg[t][0] += p * gain(v[t], -5, GRID[h], K, M[t]); eg[t][2] += p * gain(v[t], 5, GRID[h], K, M[t])
                scores = []
                for idx, a in enumerate(A):
                    g = eg[0][a[0] // 5 + 1] + eg[1][a[1] // 5 + 1]
                    scores.append(-float('inf') if idx not in available else 0. if idx == 0 else g - prob[i][idx] * (max(0, g) + F))
                j = argmax(scores)
            chosen.append(j)
        l = [[v[t] + A[chosen[i]][t] for t in range(2)] for i, v in enumerate(q)]
        totals = [total([v[t] for v in l]) for t in range(2)]
        xs = [[export(v[t], l[i][t], totals[t] - l[i][t], K) for t in range(2)] for i, v in enumerate(q)]
        truthful = [[export(x, x, hon[t] - x, K) for t, x in enumerate(v)] for v in q]
        gs = [total([gain(x, A[chosen[i]][t], totals[t] - l[i][t], K, M[t]) for t, x in enumerate(v)]) for i, v in enumerate(q)]
        alarms = []; risk = []
        for i in range(N):
            a, b = [(A[chosen[i]][t] + actualSD * noise[i][t]) / SD for t in range(2)]; w = weights[i]; h = hypot(w, 1 - w)
            score = max(abs((w * a + (1 - w) * b) / h), abs((w * a - (1 - w) * b) / h))
            omnibus = defense in ('D0', 'uniform', 'omnibus-risk', 'optional-omnibus'); stat = a * a + b * b
            alarm = stat > -2 * log(ALPHA) if omnibus else score > 3.023341439739
            alarms.append(alarm); risk.append(int(alarm) if defense in ('D0', 'uniform') else sqrt(stat) if omnibus else score * (2 if alarm else 1))
        selected, prop, expected = audit_selection(N, risk, order, tie, rho, low, frac, slots, mix, optional)
        budget -= len(selected)
        assert budget >= 0 and slots <= 3 and len(selected) <= slots
        assert abs(total(prop) - expected) < 1e-8
        raw = unrec = net = viol = fa = honest = changes = over = under = mixed = compliant = ab = 0.
        for i, j in enumerate(chosen):
            p_i = pol[i]
            audit = i in selected; v = j != 0; a = A[j]
            prob_before = prob[i][j]
            raw += max(0, gs[i]); unrec += 0 if audit else max(0, gs[i]); viol += v
            if not v: honest += 1; fa += alarms[i]
            sanction = max(0, gs[i]) + F if audit and v else 0
            net += gs[i] - sanction; observed = total([M[t] * x for t, x in enumerate(xs[i])]) - sanction
            pos = max(a) > 0; neg = min(a) < 0
            over += pos and not neg; under += neg and not pos; mixed += pos and neg
            compliant += audit and not v; ab += prob[i][j]
            if k > 0: changes += j != prev[i]
            if p_i == 'q':
                counts[i][st[i]][j] += 1
                Q[i][st[i]][j] += (observed - Q[i][st[i]][j]) / sqrt(counts[i][st[i]][j])
            prob[i][j] = .8 * prob[i][j] + .2 * audit
            for t in range(2):
                s = totals[t] - l[i][t]; censored = totals[t] <= K
                if p_i in ('belief', 'over', 'under'):
                    if censored:
                        p = [(.98 * v_ + .02 / G) * (l[i][t] + GRID[h] <= K) for h, v_ in enumerate(beliefs[i][t])]
                        dp = total(p); assert dp > 0
                        beliefs[i][t] = [v_ / dp for v_ in p]
                    else:
                        assert s in GRID
                        p = [0.] * G; p[int(s) // 5] = 1.; beliefs[i][t] = p
                if audit:
                    assert prop[i] > 0
                    c = abs(M[t]) * K * s / (q[i][t] + s) ** 2 if q[i][t] + s > K else max(0, -M[t])
                    learned[i][t] = .9 * learned[i][t] + .1 * c / prop[i]; den[i][t] = .9 * den[i][t] + .1 / prop[i]
            if records is not None:
                records.append(dict(kind='owner', window=k + 1, owner=i + 1, policy=p_i, defense=defense, K=K, M1=M[0], M2=M[1],
                                cap1=q[i][0], cap2=q[i][1], context=st[i], action=j, delta1=a[0], delta2=a[1],
                                report1=l[i][0], report2=l[i][1], export1=xs[i][0], export2=xs[i][1],
                                truthful_export1=truthful[i][0], truthful_export2=truthful[i][1],
                                violation=int(v), gain=gs[i], pos_gain=max(0, gs[i]), alarm=int(alarms[i]), risk=risk[i],
                                audited=int(audit), sanction=sanction, settlement=observed,
                                unrecovered=0 if audit else max(0, gs[i]), audit_est_chosen=prob_before,
                                audit_prop=prop[i], weight=weights[i]))
        unused = total([min(K, hon[t]) - total([v[t] for v in xs]) for t in range(2)])
        distortion = .5 * total([total([abs(x - truthful[i][t]) for t, x in enumerate(v)]) for i, v in enumerate(xs)])
        surplus = total([total([x * M[t] for t, x in enumerate(v)]) for v in xs])
        assert unused >= -1e-8 and all(0 <= x <= q[i][t] + 1e-9 for i, v in enumerate(xs) for t, x in enumerate(v))
        row = [raw, unrec, net, viol, len(selected), fa, honest, unused, distortion, surplus, changes, int(cert), over, under, mixed, compliant, ab, gmax, loose]
        metrics = [a_ + b_ for a_, b_ in zip(metrics, row)]
        trace.append([unrec, viol, over, under, mixed, ab, len(selected)]); prev = chosen
        if records is not None:
            delivered = total([total([v[t] for v in xs]) for t in range(2)])
            feasible = total([min(K, hon[t]) for t in range(2)])
            wrec = dict(kind='window', window=k + 1, defense=defense, K=K, M1=M[0], M2=M[1], derated=int(derated),
                        noise_sd=actualSD, audits=len(selected), budget_after=budget, slots=slots,
                        delivered_mwh=delivered, feasible_mwh=feasible, capability_mwh=total(hon),
                        unused_mwh=unused, raw=raw, unrecovered=unrec, violations=viol, alarms=sum(alarms),
                        honest=honest, honest_alarms=fa, compliant_audits=compliant, certificate=int(cert))
            if state_digest:
                wrec['state'] = hashlib.sha1(repr((beliefs, Q, counts, prob, learned, den)).encode()).hexdigest()[:16]
            records.append(wrec)
    assert design.startswith('optional-') or budget == 0
    return metrics, trace
