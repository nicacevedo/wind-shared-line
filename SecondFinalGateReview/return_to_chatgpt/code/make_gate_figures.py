"""Per-window learning trajectories (L1, B72 H=100) and post-switch effects (L2, B77); simple matplotlib.

Writes CSVs of per-window means with seed-level 95% intervals and PDF/PNG figures.
Usage: python3 -I code/make_gate_figures.py --pinned code/pinned_B_59fbe09 --out experiment_results/figures
"""
import argparse, csv, json, sys
from concurrent.futures import ProcessPoolExecutor
from math import sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
N = 10


def init(pinned):
    sys.path.insert(0, str(HERE)); sys.path.insert(0, pinned)
    global fl
    import fleet_logged as fl
    fl.bind(pinned)


def job(args):
    policy, design, scenario, H, B, rep, seed = args
    recs = []
    fl.episode((policy, design, scenario, H, B, 1200), rep, seed, records=recs)
    by_w = {}
    for r in recs:
        if r['kind'] != 'owner':
            continue
        d = by_w.setdefault(r['window'], [0, 0., 0.])
        d[0] += r['violation']; d[1] += r['audit_est_chosen']; d[2] += r['unrecovered']
    return policy, scenario, rep, [(w, v[0] / N, v[1] / N, v[2]) for w, v in sorted(by_w.items())]


def band(x):
    n = len(x); m = sum(x) / n; sd = sqrt(sum((v - m) ** 2 for v in x) / (n - 1)); return m, m - 1.96 * sd / sqrt(n), m + 1.96 * sd / sqrt(n)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--pinned', required=True); ap.add_argument('--out', required=True)
    a = ap.parse_args(); init(a.pinned)
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    jobs = [(p, 'D2', 'stationary', 100, 100, r, 20261210) for p in ('belief', 'q', 'fixed') for r in range(100)]
    jobs += [(p, 'D0', s, 50, 50, r, 20261210) for p in ('belief', 'q', 'fixed') for s in ('stationary', 'defense-switch') for r in range(100)]
    with ProcessPoolExecutor(initializer=init, initargs=(a.pinned,)) as ex:
        res = list(ex.map(job, jobs, chunksize=10))
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    # ---- L1 per-window series
    rows = []; series = {}
    for p in ('belief', 'q', 'fixed'):
        R = [x for x in res if x[0] == p and x[1] == 'stationary' and len(x[3]) == 100]
        for w in range(100):
            v = band([x[3][w][1] for x in R]); e = band([x[3][w][2] for x in R])
            rows.append(dict(policy=p, window=w + 1, violation_mean=v[0], violation_lo=v[1], violation_hi=v[2], audit_est_chosen_mean=e[0], audit_est_lo=e[1], audit_est_hi=e[2], seeds=len(R)))
            series.setdefault(p, []).append((w + 1, *v, *e))
    with open(out / 'L1_B72_H100_per_window.csv', 'w', newline='') as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0])); wr.writeheader(); wr.writerows(rows)
    lab = {'belief': 'belief learner', 'q': 'contextual action-value', 'fixed': 'fixed over-report'}
    fig, ax = plt.subplots(1, 2, figsize=(9, 3.2))
    for p, c in (('belief', 'C0'), ('q', 'C1'), ('fixed', 'C7')):
        s = series[p]; w = [x[0] for x in s]
        ax[0].plot(w, [100 * x[1] for x in s], color=c, label=lab[p]); ax[0].fill_between(w, [100 * x[2] for x in s], [100 * x[3] for x in s], color=c, alpha=.2, lw=0)
        if p != 'fixed':
            ax[1].plot(w, [100 * x[4] for x in s], color=c, label=lab[p]); ax[1].fill_between(w, [100 * x[5] for x in s], [100 * x[6] for x in s], color=c, alpha=.2, lw=0)
    for x in (20.5, 50.5):
        ax[0].axvline(x, color='k', lw=.5, ls=':'); ax[1].axvline(x, color='k', lw=.5, ls=':')
    ax[0].axhline(100 * .08 * 8 / 9, color='C0', lw=.6, ls='--'); ax[0].text(99, 100 * .08 * 8 / 9 - 5.5, 'belief exploration floor 7.1%', ha='right', fontsize=7, color='C0')
    ax[0].set_xlabel('decision window'); ax[0].set_ylabel('owners violating (%)'); ax[0].set_ylim(0, 105); ax[0].legend(fontsize=7, loc='center right')
    ax[1].set_xlabel('decision window'); ax[1].set_ylabel('audit-rate estimate,\nchosen action (%)'); ax[1].legend(fontsize=7)
    fig.suptitle('B72, D2, one audit per window, H=100: mean over 100 seeds (95% band)', fontsize=9)
    fig.tight_layout(rect=(0, 0, 1, .94)); fig.savefig(out / 'L1_B72_within_episode.pdf'); fig.savefig(out / 'L1_B72_within_episode.png', dpi=200); plt.close(fig)
    # ---- L2 per-window violation, D0 throughout vs switch
    fig, ax = plt.subplots(1, 1, figsize=(5, 3.2)); rows = []; pre = {}
    for p, c in (('belief', 'C0'), ('q', 'C1')):
        for s, ls in (('stationary', '-'), ('defense-switch', '--')):
            R = [x for x in res if x[0] == p and x[1] == s and len(x[3]) == 50]   # B77 arms only (H=50), not the L1 H=100 runs
            assert len(R) == 100, (p, s, len(R))
            m = [band([x[3][w][1] for x in R]) for w in range(50)]
            pre[(p, s)] = [v[0] for v in m[:25]]
            ax.plot(range(1, 51), [100 * v[0] for v in m], color=c, ls=ls, label=f"{lab[p]}, {'D0 throughout' if s == 'stationary' else 'D0 to D2 at window 26'}")
            rows += [dict(policy=p, arm=s, window=w + 1, violation_mean=v[0], lo=v[1], hi=v[2]) for w, v in enumerate(m)]
    for p in ('belief', 'q'):   # the two arms are identical before the switch (L2 check), so the plotted means must coincide
        assert pre[(p, 'stationary')] == pre[(p, 'defense-switch')], p
    ax.axvline(25.5, color='k', lw=.6, ls=':'); ax.set_xlabel('decision window'); ax.set_ylabel('owners violating (%)'); ax.legend(fontsize=7)
    ax.set_title('B77: identical histories before the switch (100/100 seeds)', fontsize=9)
    fig.tight_layout(); fig.savefig(out / 'L2_B77_switch.pdf'); fig.savefig(out / 'L2_B77_switch.png', dpi=200); plt.close(fig)
    with open(out / 'L2_B77_per_window.csv', 'w', newline='') as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0])); wr.writeheader(); wr.writerows(rows)
    print('figures written to', out)


if __name__ == '__main__':
    main()
