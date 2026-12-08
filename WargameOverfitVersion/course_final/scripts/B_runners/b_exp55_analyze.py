"""Per-week variability and per-window denominators for experiment 55 rerun (read-only use of branch code)."""
import json, os, sys
from pathlib import Path
import numpy as np
SRC = Path(os.environ['B_OPS'])
sys.path.insert(0, str(SRC / 'core'))
from operational import scenario, optimize, shifts, power, ALPHA, MODELS
from scipy.stats import chi2, ncx2

OUT = Path(os.environ.get('CF', Path(__file__).resolve().parents[2])) / 'results/B_exp55'
DAT = OUT / '55-operational-storage-masking_default_run1_H168_T4.dat'
blocks = [b for b in DAT.read_text().split('\n\n\n')]
def rows(b):
    return np.array([[float(x) for x in l.split()] for l in b.splitlines() if l and not l.startswith('#')])
rep = rows(blocks[2])
summ = rows(blocks[3])
names = ['aggregate', 'agg+end SOC', 'agg+full SOC', 'components']
res = {'per_week': {}, 'doc_check': {}}
gain = rep[:, 1]
res['per_week']['gain'] = dict(mean=gain.mean(), sd=gain.std(ddof=1), min=gain.min(), max=gain.max(),
                               p05=np.percentile(gain, 5), p95=np.percentile(gain, 95))
for k, n in enumerate(names):
    d = {}
    for j, v in enumerate(('power', 'power_mc', 'null_mc')):
        x = rep[:, 3 + 3*k + j]
        d[v] = dict(mean=x.mean(), se=x.std(ddof=1)/np.sqrt(len(x)), sd=x.std(ddof=1), min=x.min(), max=x.max(),
                    p05=np.percentile(x, 5), p95=np.percentile(x, 95))
    res['per_week'][n] = d
# identity check: aggregate null == aggregate alt (same noise matrix, zero shift)
res['aggregate_null_equals_alt_every_week'] = bool(np.array_equal(rep[:, 4], rep[:, 5]))

# Recompute per-window analytical power for all 100 weeks x 42 windows (deterministic, no noise draws)
H, T, R, seed = 168, 4, 100, 20261207
nwin = H // T
P = np.empty((R, nwin, 4)); NZ = np.empty((R, nwin, 4), bool)
for r in range(R):
    s = scenario(H, np.random.default_rng(np.random.SeedSequence([seed, 55, r, 0])))
    h, z = optimize(s)
    for j in range(nwin):
        sl = slice(j*T, (j+1)*T)
        for k, sh in enumerate(shifts(h[sl], z[sl])):
            d = len(sh); lam = float(sh @ sh)
            P[r, j, k] = ncx2.sf(chi2.isf(ALPHA, d), d, lam)
            NZ[r, j, k] = lam > 1e-12
res['recomputed_mean_power_matches_dat'] = [float(abs(P[:, :, k].mean() - summ[k, 1])) for k in range(4)]
den = {}
for k, n in enumerate(names):
    nz = NZ[:, :, k]
    pk = P[:, :, k]
    den[n] = dict(
        windows_total=int(nz.size), windows_with_nonzero_shift=int(nz.sum()), share_nonzero=float(nz.mean()),
        unconditional_mean_power=float(pk.mean()),
        conditional_mean_power_given_nonzero_shift=(float(pk[nz].mean()) if nz.any() else None),
        per_window_power_max=float(pk.max()), per_window_power_p95=float(np.percentile(pk, 95)),
        share_windows_power_ge_0_5=float((pk >= .5).mean()),
        weeks_with_any_window_power_ge_0_5=int(((pk >= .5).any(axis=1)).sum()),
        prob_any_alarm_in_week_mean=float((1 - np.prod(1 - pk, axis=1)).mean()),
    )
res['per_window_denominators_analytic'] = den
# windows where the aggregate-null profile has any nonzero component shift (h != 0)
res['share_windows_h_nonzero'] = float(NZ[:, :, 3].mean())
res['window_position_share_nonzero_components'] = [float(NZ[:, j::6, 3].mean()) for j in range(6)]
res['window_position_share_nonzero_fullSOC'] = [float(NZ[:, j::6, 2].mean()) for j in range(6)]

def conv(o):
    if isinstance(o, dict): return {k: conv(v) for k, v in o.items()}
    if isinstance(o, list): return [conv(v) for v in o]
    if isinstance(o, (np.floating,)): return float(o)
    return o
out = OUT / 'analysis_default_H168_T4.json'
out.write_text(json.dumps(conv(res), indent=2) + '\n')
print(json.dumps(conv(res), indent=1))
