"""Summarize the matched historical-input benchmark (Scope Q1-Q2, D3 c-d).

Inputs: owner_day.csv and policy_day_diagnostics.csv written by A_matched_benchmark.py
(HiGHS = pinned default; GUROBI = independent cross-check), plus the committed
results/coordination_information/daily.csv of Repo A at the pinned commit.

Replication unit: operating day (60 complete days, 2025-03-01..2025-04-30). Paired
intervals resample days (10,000 draws, seed 6974, as in the repository) and a paired
t interval is reported alongside. All quantities are realized dollars per day (fleet)
or per owner-day; attempted overflow is MWh/day of planned requests above K.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import t as student_t

ORDER = ["C_P", "D_P_EQ_FULL", "D_P_EQ_NONE", "RULE_A"]
LABEL = {"C_P": "Central planner (benchmark)", "D_P_EQ_FULL": "Decentralized eps-Nash, rival plans known (individual; aggregate-only cell identical)",
         "D_P_EQ_NONE": "Decentralized, zero-rival forecast", "RULE_A": "Fixed price-threshold rule (all owners)"}


def boot(v, seed=6974, n=10000):
    v = np.asarray(v, float); m = np.random.default_rng(seed).choice(v, (n, len(v))).mean(axis=1)
    return float(np.quantile(m, .025)), float(np.quantile(m, .975))


def tci(v):
    v = np.asarray(v, float); se = v.std(ddof=1) / np.sqrt(len(v)); h = student_t.ppf(.975, len(v) - 1) * se
    return float(v.mean() - h), float(v.mean() + h)


def fleet(owner):
    return owner.groupby(["day", "policy"]).agg(margin=("operating_margin", "sum"), net=("net_settlement", "sum"),
                                                fees=("fee_share", "sum"), calib=("threshold_calibration_day", "first")).reset_index()


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--bench", type=Path, required=True)
    ap.add_argument("--committed", type=Path, required=True, help="A@pin results/coordination_information/daily.csv")
    ap.add_argument("--out", type=Path, required=True); a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True)
    res = {}
    own = pd.read_csv(a.bench / "highs/owner_day.csv"); dg = pd.read_csv(a.bench / "highs/policy_day_diagnostics.csv")
    own_g = pd.read_csv(a.bench / "gurobi_crosscheck/owner_day.csv"); dg_g = pd.read_csv(a.bench / "gurobi_crosscheck/policy_day_diagnostics.csv")
    fl = fleet(own).merge(dg[["day", "policy", "attempted_overflow_mwh", "realized_overflow_mwh"]], on=["day", "policy"])
    flg = fleet(own_g).merge(dg_g[["day", "policy", "attempted_overflow_mwh"]], on=["day", "policy"])

    # 1. Reproduction of committed coordination results (same cells, same solver default)
    com = pd.read_csv(a.committed)
    rep = fl.merge(com, left_on=["day", "policy"], right_on=["day", "cell"])
    rep["d_margin"] = rep.margin - rep.energy_margin; rep["d_overflow"] = rep.attempted_overflow_mwh - rep.attempted_overflow
    rep[["day", "policy", "margin", "energy_margin", "d_margin", "attempted_overflow_mwh", "attempted_overflow", "d_overflow"]].to_csv(a.out / "reproduction_vs_committed.csv", index=False)
    res["reproduction"] = {p: dict(days=int(len(g)), max_abs_margin_diff_usd=float(g.d_margin.abs().max()),
                                   max_abs_overflow_diff_mwh=float(g.d_overflow.abs().max()),
                                   mean_margin_rerun=float(g.margin.mean()), mean_margin_committed=float(g.energy_margin.mean()))
                           for p, g in rep.groupby("policy")}

    # 2. Solver cross-check (Gurobi vs HiGHS)
    x = fl.merge(flg, on=["day", "policy"], suffixes=("_highs", "_gurobi"))
    x["d"] = x.margin_gurobi - x.margin_highs
    res["gurobi_crosscheck"] = {p: dict(max_abs_fleet_margin_diff_usd=float(g.d.abs().max()),
                                        mean_diff_usd=float(g.d.mean()),
                                        max_abs_overflow_diff_mwh=float((g.attempted_overflow_mwh_gurobi - g.attempted_overflow_mwh_highs).abs().max()),
                                        mean_margin_gurobi=float(g.margin_gurobi.mean()))
                                for p, g in x.groupby("policy")}
    x.to_csv(a.out / "solver_crosscheck_gurobi_vs_highs.csv", index=False)

    # 3. Convergence diagnostics for the decentralized arms
    conv = {}
    for name, d in (("highs", dg), ("gurobi", dg_g)):
        for p in ["D_P_EQ_FULL", "D_P_EQ_NONE"]:
            g = d[d.policy == p]
            conv[f"{name}:{p}"] = dict(days=int(len(g)), nonconverged_days=int((~g.converged.astype(bool)).sum()),
                                       max_unilateral_gain_usd_max=float(g.max_unilateral_gain_usd.max()),
                                       max_unilateral_gain_usd_median=float(g.max_unilateral_gain_usd.median()),
                                       min_game_converged_hours_frac=float(g.game_converged_hours_frac.min()),
                                       max_sweeps_in_any_hour=int(g.max_sweeps_in_hour.max()))
    res["convergence"] = conv
    res["physical_checks"] = dict(max_realized_overflow_mwh=float(dg.realized_overflow_mwh.max()),
                                  min_terminal_soc_gap_mwh=float(dg.min_terminal_soc_gap_mwh.min()),
                                  simultaneous_charge_discharge_hours=int(dg.simultaneous_hours.fillna(0).sum()))

    # 4. Matched comparison table
    rows = []
    for subset, sel in (("all 60 days", fl), ("30 held-out days (thresholds not calibrated on them)", fl[~fl.calib])):
        piv = {m: sel.pivot(index="day", columns="policy", values=m) for m in ["margin", "net", "attempted_overflow_mwh"]}
        for p in ORDER:
            r = dict(subset=subset, policy=p, label=LABEL[p], days=int(piv["margin"][p].notna().sum()),
                     fleet_margin_mean=piv["margin"][p].mean(), fleet_margin_sd=piv["margin"][p].std(ddof=1),
                     fleet_net_mean=piv["net"][p].mean(), attempted_overflow_mean=piv["attempted_overflow_mwh"][p].mean())
            for ref in ["RULE_A", "D_P_EQ_FULL"]:
                if p == ref: continue
                dlt = (piv["margin"][p] - piv["margin"][ref]).to_numpy()
                lo, hi = boot(dlt); tlo, thi = tci(dlt)
                r[f"margin_minus_{ref}_mean"] = dlt.mean(); r[f"margin_minus_{ref}_boot95"] = f"[{lo:.2f}, {hi:.2f}]"
                r[f"margin_minus_{ref}_t95"] = f"[{tlo:.2f}, {thi:.2f}]"
                r[f"margin_minus_{ref}_p05_day"] = float(np.quantile(dlt, .05)); r[f"margin_minus_{ref}_worst_day"] = float(dlt.min())
                r[f"margin_minus_{ref}_days_positive"] = int((dlt > 1e-6).sum())
                dn = (piv["net"][p] - piv["net"][ref]).to_numpy(); lo, hi = boot(dn)
                r[f"net_minus_{ref}_mean"] = dn.mean(); r[f"net_minus_{ref}_boot95"] = f"[{lo:.2f}, {hi:.2f}]"
            rows.append(r)
    tab = pd.DataFrame(rows); tab.to_csv(a.out / "matched_policy_comparison.csv", index=False)

    # 5. Individual owners (all 60 days)
    ind = own.groupby(["policy", "owner"]).agg(margin_mean=("operating_margin", "mean"), net_mean=("net_settlement", "mean"),
                                               fee_mean=("fee_share", "mean")).reset_index()
    ind.to_csv(a.out / "owner_means.csv", index=False)
    piv_o = own.pivot_table(index=["day", "owner"], columns="policy", values="net_settlement")
    od = []
    for o, g in piv_o.groupby(level="owner"):
        for p in ["D_P_EQ_FULL", "C_P", "D_P_EQ_NONE"]:
            d = (g[p] - g["RULE_A"]).to_numpy(); lo, hi = boot(d)
            od.append(dict(owner=o, policy=p, net_minus_rule_mean=d.mean(), boot_lo=lo, boot_hi=hi, days_worse_than_rule=int((d < -1e-6).sum())))
    pd.DataFrame(od).to_csv(a.out / "owner_net_vs_rule.csv", index=False)
    res["rule_thresholds"] = json.loads((a.bench / "highs/metadata.json").read_text())["rule_thresholds_usd_per_mwh"]
    (a.out / "benchmark_checks.json").write_text(json.dumps(res, indent=2))
    print(json.dumps(res, indent=2))
    with pd.option_context("display.width", 250, "display.max_columns", 30, "display.float_format", "{:,.2f}".format):
        print(tab[["subset", "policy", "days", "fleet_margin_mean", "fleet_margin_sd", "fleet_net_mean", "attempted_overflow_mean",
                   "margin_minus_RULE_A_mean", "margin_minus_RULE_A_boot95", "margin_minus_RULE_A_days_positive",
                   "margin_minus_D_P_EQ_FULL_mean", "margin_minus_D_P_EQ_FULL_boot95"]].to_string(index=False))
        print(pd.DataFrame(od).to_string(index=False))


if __name__ == "__main__":
    main()
