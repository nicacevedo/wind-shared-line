"""Learning characterization from the committed Repo A records (Scope Q3-Q4, D3 e).

Reads only committed outputs of `code/scripts/opponent_learning.py` at the pinned
commit (results/matched_beliefs/*.csv) plus the deterministic rival forecasts that
the learner itself uses (`wargame.learning.opponent.paths`, no solver). Nothing is
re-optimized and no hidden information is given to the learner: rival requests from
the simulator are used ONLY to score forecasts after the fact.

Semantics verified in the source:
  * column `prior` is b_t, the belief carried into hour t (used for the hour-t plan);
    the mixed prior p_t = 0.02 + 0.96 b_t is formed inside `update()`;
  * column `posterior` is b_{t+1} after the hour-t observation;
  * observation type: request <= 1e-8 -> none (b_{t+1} = p_t); request - accepted >
    1e-8 -> exact rival aggregate revealed; otherwise -> upper bound (censored).

Usage: python A_learning_analysis.py --upstream /path/to/A@2c542f3 --out DIR
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

FOCAL_FARM = 2  # WIND2 (FOCAL index 1 in the script)
FIELDS = ["charge_request", "discharge_request", "curtail_request"]


def bootstrap(vals, seed=6974, draws=10000):
    """Documented scheme: resample paired operating days, 10,000 draws, seed 6974."""
    vals = np.asarray(vals, float)
    m = np.random.default_rng(seed).choice(vals, (draws, len(vals))).mean(axis=1)
    return float(np.quantile(m, .025)), float(np.quantile(m, .975))


def t_interval(vals):
    from scipy.stats import t
    vals = np.asarray(vals, float); n = len(vals); se = vals.std(ddof=1) / np.sqrt(n)
    h = t.ppf(.975, n - 1) * se
    return float(vals.mean() - h), float(vals.mean() + h)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--upstream", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True); a = ap.parse_args()
    up = a.upstream.resolve(); out = a.out.resolve(); out.mkdir(parents=True, exist_ok=True)
    src = up / "results/matched_beliefs"
    hourly = pd.read_csv(src / "hourly.csv"); daily_pub = pd.read_csv(src / "daily.csv")
    paired_pub = pd.read_csv(src / "paired_summary.csv"); recog_pub = pd.read_csv(src / "recognition.csv")
    res = {}

    # ---- 1. Recompute paired daily comparisons (adaptive regime) --------------------
    ad = hourly[hourly.regime == "adaptive"].set_index(["method", "day", "hour", "farm"]).sort_index()
    rows = []
    for ref in ["frozen", "persistence"]:
        delta = ad.loc["update"][FIELDS + ["net", "energy_margin"]] - ad.loc[ref][FIELDS + ["net", "energy_margin"]]
        for day, g in delta.groupby(level="day"):
            own = g.index.get_level_values("farm") == FOCAL_FARM
            mx = g[FIELDS].abs().max(axis=1)
            rec = dict(reference=ref, day=day, focal_net=g.net[own].sum(), peer_net=g.net[~own].sum(),
                       fleet_net=g.net.sum(), fleet_energy=g.energy_margin.sum())
            for tol in (1e-6, 1e-5, 1e-4, 1e-3, 1e-2):
                rec[f"focal_changes_tol{tol:g}"] = int((mx[own] > tol).sum())
                rec[f"peer_changes_tol{tol:g}"] = int((mx[~own] > tol).sum())
            rows.append(rec)
    daily = pd.DataFrame(rows); daily.to_csv(out / "paired_daily_recomputed.csv", index=False)
    chk = daily.merge(daily_pub, on=["reference", "day"], suffixes=("", "_pub"))
    res["daily_match_max_abs_focal_net"] = float((chk.focal_net - chk.focal_net_pub).abs().max())
    res["daily_match_focal_changes"] = bool((chk["focal_changes_tol1e-05"] == chk.focal_dispatch_changes).all())
    summ = []
    for ref, g in daily.groupby("reference"):
        for metric in ["focal_net", "peer_net", "fleet_net", "fleet_energy"]:
            v = g[metric].to_numpy(); lo, hi = bootstrap(v); tlo, thi = t_interval(v)
            pub = paired_pub[(paired_pub.reference == ref) & (paired_pub.metric == metric)].iloc[0]
            summ.append(dict(reference=ref, metric=metric, n_days=len(v), mean=v.mean(), sd=v.std(ddof=1),
                             boot_lo=lo, boot_hi=hi, t_lo=tlo, t_hi=thi, min=v.min(), max=v.max(),
                             days_positive=int((v > 1e-6).sum()), days_negative=int((v < -1e-6).sum()),
                             days_zero=int((np.abs(v) <= 1e-6).sum()),
                             published_mean=pub["mean"], published_lo=pub["low"], published_hi=pub["high"]))
        for tol in (1e-6, 1e-5, 1e-4, 1e-3, 1e-2):
            summ.append(dict(reference=ref, metric=f"focal_changes_total_tol{tol:g}", n_days=len(g),
                             mean=float(g[f"focal_changes_tol{tol:g}"].sum())))
            summ.append(dict(reference=ref, metric=f"peer_changes_total_tol{tol:g}", n_days=len(g),
                             mean=float(g[f"peer_changes_tol{tol:g}"].sum())))
    pd.DataFrame(summ).to_csv(out / "paired_summary_recomputed.csv", index=False)

    # ---- 2. Recognition (scripted rival: fixed A vs switch to B at noon) -------------
    foc = hourly[hourly.farm == FOCAL_FARM].copy()
    rec_rows = []
    for (regime, method, day), g in foc[foc.regime != "adaptive"].groupby(["regime", "method", "day"]):
        g = g.sort_values("hour")
        post = g.posterior.to_numpy(); prior = g.prior.to_numpy()
        rec_rows.append(dict(regime=regime, method=method, day=day,
                             B_before_noon=bool(g.loc[g.hour == 12, "prior"].iloc[0] >= .75),
                             B_after_noon=bool((g.loc[g.hour >= 12, "posterior"] >= .75).any()),
                             hours_post_ge_075=int((post >= .75).sum()),
                             hours_post_le_025=int((post <= .25).sum()),
                             end_of_day_belief=float(post[-1]),
                             mean_belief_after_noon=float(g.loc[g.hour >= 12, "posterior"].mean()),
                             mean_belief_before_noon=float(g.loc[g.hour < 12, "posterior"].mean()),
                             sd_belief=float(post.std(ddof=1)),
                             max_abs_dev_from_half=float(np.abs(post - .5).max()),
                             crossings_of_half=int((np.diff(np.sign(np.r_[prior[0], post] - .5)) != 0).sum()),
                             last_hour_abs_change_gt_001=int(np.max(np.where(np.abs(post - prior) > .01)[0], initial=-1))))
    recog = pd.DataFrame(rec_rows); recog.to_csv(out / "recognition_recomputed.csv", index=False)
    upd = recog[recog.method == "update"]
    pub = recog_pub.set_index(["regime", "day"]).sort_index()
    mine = upd.set_index(["regime", "day"]).sort_index()
    res["recognition_matches_published"] = bool((mine.B_after_noon == pub.B_after_noon).all()
                                                and (mine.hours_post_ge_075 == pub.B_hours).all())
    res["recognition_counts"] = {r: int(g.B_after_noon.sum()) for r, g in upd.groupby("regime")}
    # Paired-by-day contrast of the afternoon belief: switch minus fixed (same 20 days)
    piv = upd.pivot(index="day", columns="regime", values="mean_belief_after_noon")
    dlt = (piv["switch"] - piv["fixed"]).to_numpy(); lo, hi = bootstrap(dlt)
    res["afternoon_belief_switch_minus_fixed"] = dict(mean=float(dlt.mean()), boot_lo=lo, boot_hi=hi,
                                                      days_positive=int((dlt > 0).sum()), n=len(dlt))

    # ---- 3. Observation types, belief dynamics (focal, update arm, all regimes) ------
    fu = foc[foc.method == "update"].copy()
    fu["obs"] = np.where(fu.request <= 1e-8, "none", np.where(fu.request - fu.accepted > 1e-8, "exact", "bound"))
    obs = fu.groupby(["regime", "obs"]).size().unstack(fill_value=0)
    obs["hours"] = obs.sum(axis=1); obs.to_csv(out / "observation_types.csv")
    # verify no-information hours follow the analytic contraction b' = .02 + .96 b
    none = fu[fu.obs == "none"]
    res["no_information_hours"] = int(len(none))
    res["no_information_rule_max_err"] = float((none.posterior - (.02 + .96 * none.prior)).abs().max()) if len(none) else None
    dyn = []
    for (regime, day), g in fu.groupby(["regime", "day"]):
        g = g.sort_values("hour"); post = g.posterior.to_numpy(); prior = g.prior.to_numpy()
        dyn.append(dict(regime=regime, day=day, end_of_day_belief=post[-1], sd_belief=post.std(ddof=1),
                        max_abs_dev_from_half=np.abs(post - .5).max(),
                        hours_abs_update_lt_001=int((np.abs(post - prior) < .01).sum()),
                        crossings_of_half=int((np.diff(np.sign(np.r_[prior[0], post] - .5)) != 0).sum()),
                        hours_post_ge_075=int((post >= .75).sum())))
    dyn = pd.DataFrame(dyn); dyn.to_csv(out / "belief_dynamics_by_day.csv", index=False)
    dyn.drop(columns="day").groupby("regime").agg(["mean", "std", "min", "max"]).to_csv(out / "belief_dynamics_summary.csv")
    # per-hour distribution for the figure
    band = fu.groupby(["regime", "hour"]).posterior.describe(percentiles=[.1, .25, .5, .75, .9])
    band.to_csv(out / "belief_by_hour_quantiles.csv")

    # ---- 4. One-step forecast error vs simulator ground truth (evaluation only) ------
    os.chdir(up); sys.path.insert(0, str(up / "code"))
    from wargame.experiments.io import assess_complete_days, load_config
    from wargame.learning.opponent import Day, Plant, paths
    from wargame.model.env import build_episode
    cfg = load_config(Path("config/base.yaml")); names = cfg["data"]["primary_agents"]
    dates, _ = assess_complete_days(cfg, names)
    eps = [build_episode(d, names, cfg) for d in dates]
    b = [x.battery for x in eps[0].agents]
    p = Plant(names, eps[0].nameplates, np.array([v.P for v in b]), np.array([v.E for v in b]),
              eps[0].K, b[0].eta_c, b[0].eta_d, b[0].c_deg, cfg["battery"]["eps_tiebreak_usd_per_mwh"])
    thr = np.quantile(np.concatenate([e.pi_RT for e in eps[:30]]), [[.5, .75], [.25, .99]])
    i = FOCAL_FARM - 1
    fc = {str(e.day): paths(Day(str(e.day), e.W, e.pi_RT), p, i, thr)[0] for e in eps[-20:]}
    K = float(eps[0].K)
    err = []
    for (regime, method, day), g in hourly.groupby(["regime", "method", "day"]):
        g = g.sort_values(["hour", "farm"])
        rival = g[g.farm != FOCAL_FARM].groupby("hour").request.sum().to_numpy()
        f = g[g.farm == FOCAL_FARM].sort_values("hour")
        bt = f.prior.to_numpy(); F = fc[day]
        pred = (1 - bt) * F[0] + bt * F[1]
        if method == "persistence":  # reconstruct the script's `last` state
            last = .5 * (p.N.sum() - p.N[i]); pp = []
            for q, acc in zip(f.request, f.accepted):
                pp.append(last)
                if q - acc > 1e-8: last = K * q / acc - q
            pred = np.array(pp)
        for h in range(24):
            err.append(dict(regime=regime, method=method, day=day, hour=h, belief=bt[h], forecast=pred[h],
                            rival_actual=rival[h], abs_error=abs(pred[h] - rival[h]),
                            fA=F[0][h], fB=F[1][h]))
    err = pd.DataFrame(err); err.to_csv(out / "forecast_error_hourly.csv", index=False)
    es = err.groupby(["regime", "method"]).abs_error.agg(["mean", "median", "max"]).reset_index()
    # paired daily MAE difference, update minus frozen
    dm = err.groupby(["regime", "method", "day"]).abs_error.mean().unstack("method")
    pe = []
    for regime, g in dm.groupby(level="regime"):
        d = (g["update"] - g["frozen"]).to_numpy(); lo, hi = bootstrap(d)
        pe.append(dict(regime=regime, mae_update=g["update"].mean(), mae_frozen=g["frozen"].mean(),
                       paired_diff=d.mean(), boot_lo=lo, boot_hi=hi, days_update_better=int((d < 0).sum()), n=len(d)))
    pd.DataFrame(pe).to_csv(out / "forecast_error_paired.csv", index=False); es.to_csv(out / "forecast_error_summary.csv", index=False)
    res["K_MW"] = K; res["rule_thresholds"] = thr.tolist()
    res["eval_days"] = [str(e.day)[:10] for e in eps[-20:]]
    res["upstream_commit"] = os.popen(f"git -C {up} rev-parse HEAD").read().strip()
    (out / "learning_checks.json").write_text(json.dumps(res, indent=2, default=float))
    print(json.dumps(res, indent=2, default=float))


if __name__ == "__main__":
    main()
