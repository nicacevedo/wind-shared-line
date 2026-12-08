"""Report tables (CSV + LaTeX fragments) from saved course_final/results files.

Usage:  python make_tables.py      (numpy only; no simulation is run)
Writes: table1_dispatch, table2_learning, table3_contested, table4_design (.csv, .tex)
"""
import csv
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RES = HERE.parent / "results"


def rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def dat(path):
    return [list(map(float, l.split())) for l in open(path) if l.strip() and not l.startswith("#")]


def write(name, header, body, tex_header, tex_rows, colspec):
    with open(HERE / f"{name}.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(header); w.writerows(body)
    lines = [f"\\begin{{tabular}}{{{colspec}}}\\toprule", " & ".join(tex_header) + "\\\\\\midrule"]
    lines += [" & ".join(r) + "\\\\" for r in tex_rows]
    lines.append("\\bottomrule\\end{tabular}")
    (HERE / f"{name}.tex").write_text("\n".join(lines) + "\n")


def boot(v, seed=6974, draws=10000):
    m = np.random.default_rng(seed).choice(v, (draws, len(v))).mean(axis=1)
    return np.quantile(m, .025), np.quantile(m, .975)


def money(x):
    return f"{x:,.0f}"


# ------------------------------------------------------------- Table 1: RQ1 (Repo A, 60 days)
def table1():
    od = rows(RES / "A_rule_benchmark/highs/owner_day.csv")
    fleet = defaultdict(float); held = {}
    for r in od:
        fleet[(r["policy"], r["day"])] += float(r["operating_margin"])
        held[r["day"]] = r["threshold_calibration_day"] == "False"
    days = sorted({d for _, d in fleet}); assert len(days) == 60 and sum(held.values()) == 30
    comp = {(r["subset"], r["policy"]): r for r in rows(RES / "A_rule_benchmark/analysis/matched_policy_comparison.csv")}
    conv = json.load(open(RES / "A_rule_benchmark/analysis/benchmark_checks.json"))["convergence"]
    pols = [("RULE_A", "Fixed price-threshold rule"), ("D_P_EQ_NONE", "Optimizing, zero-rival forecast"),
            ("D_P_EQ_FULL", "$\\varepsilon$-Nash, rival plans known"), ("C_P", "Central planner (benchmark)")]
    body, tex = [], []
    for p, lab in pols:
        r = comp[("all 60 days", p)]
        if p == "RULE_A":
            d = dm = lo = hi = pos = hd = hlo = hhi = np.nan
        else:
            v = np.array([fleet[(p, d)] - fleet[("RULE_A", d)] for d in days])
            vh = np.array([fleet[(p, d)] - fleet[("RULE_A", d)] for d in days if held[d]])
            d, dm, pos = v.mean(), np.median(v), int((v > 1e-6).sum()); lo, hi = boot(v)
            hd = vh.mean(); hlo, hhi = boot(vh)
            assert abs(d - float(r["margin_minus_RULE_A_mean"])) < 1e-6
        body.append([p, float(r["fleet_margin_mean"]), float(r["fleet_net_mean"]), float(r["attempted_overflow_mean"]),
                     d, lo, hi, dm, pos, hd, hlo, hhi])
        if p == "RULE_A":
            tex.append([lab, money(float(r["fleet_margin_mean"])), money(float(r["fleet_net_mean"])),
                        f"{float(r['attempted_overflow_mean']):.0f}", "--", "--", "--", "--"])
        else:
            tex.append([lab, money(float(r["fleet_margin_mean"])), money(float(r["fleet_net_mean"])),
                        f"{float(r['attempted_overflow_mean']):.0f}", f"{money(d)} [{money(lo)}, {money(hi)}]",
                        money(dm), f"{pos}/60", f"{money(hd)} [{money(hlo)}, {money(hhi)}]"])
    write("table1_dispatch",
          ["policy", "fleet_margin_usd_day", "fleet_net_after_fee_usd_day", "attempted_overflow_mwh_day",
           "margin_minus_rule_mean", "boot95_lo", "boot95_hi", "margin_minus_rule_median", "days_positive_of_60",
           "heldout30_minus_rule_mean", "heldout30_boot95_lo", "heldout30_boot95_hi"], body,
          ["Policy (5 owners, 60 days)", "Margin", "Net of fee", "Overflow", "$\\Delta$ vs rule, mean [95\\% CI]",
           "Median $\\Delta$", "Days $>0$", "Held-out 30 days $\\Delta$"], tex, "@{}lrrrrrrr@{}")
    return conv


# ------------------------------------------------------------- Table 2: RQ2 (Repo A, 20 days)
def table2():
    ps = {(r["reference"], r["metric"]): r for r in rows(RES / "A_learning/paired_summary_recomputed.csv")}
    chk = json.load(open(RES / "A_learning/learning_checks.json"))
    fe = {r["regime"]: r for r in rows(RES / "A_learning/forecast_error_paired.csv")}
    obs = {r["regime"]: r for r in rows(RES / "A_learning/observation_types.csv")}
    rc = chk["recognition_counts"]; ab = chk["afternoon_belief_switch_minus_fixed"]
    f = lambda r: f"{float(r['mean']):+,.2f} [{float(r['boot_lo']):+,.2f}, {float(r['boot_hi']):+,.2f}]"
    items = [
        ("Focal net, updating minus frozen 50/50 (\\$/day)", f(ps[("frozen", "focal_net")])),
        ("Fleet net, updating minus frozen (\\$/day)", f(ps[("frozen", "fleet_net")])),
        ("Focal hours with a changed decision (of 480)", f"{float(ps[('frozen', 'focal_changes_total_tol1e-05')]['mean']):.0f}; peers {float(ps[('frozen', 'peer_changes_total_tol1e-05')]['mean']):.0f}/1,920"),
        ("Focal net, two-policy predictor minus persistence (\\$/day)", f(ps[("persistence", "focal_net")])),
        ("Rival-forecast MAE, updating minus frozen (MW)",
         f"{float(fe['adaptive']['paired_diff']):+.2f} [{float(fe['adaptive']['boot_lo']):+.2f}, {float(fe['adaptive']['boot_hi']):+.2f}]"),
        ("Observation types, exact / bound / none (hours)", f"{obs['adaptive']['exact']} / {obs['adaptive']['bound']} / {obs['adaptive']['none']}"),
        ("Days posterior $\\ge .75$ after noon: switch / fixed", f"{rc['switch']}/20 / {rc['fixed']}/20"),
        ("Afternoon mean belief, switch minus fixed", f"{ab['mean']:+.3f} [{ab['boot_lo']:+.3f}, {ab['boot_hi']:+.3f}]"),
    ]
    write("table2_learning", ["quantity", "value_mean_[boot95]"], items,
          ["Quantity (20 April 2025 days, focal owner WIND2)", "Mean [paired 95\\% bootstrap CI]"], items, "@{}lr@{}")


# ------------------------------------------------------------- Table 3: contested (A and B)
def table3():
    ps = {(r["case"], r["metric"]): r for r in rows(RES / "A_violations/paired_summary.csv")}
    det = rows(RES / "A_violations/reserve_detection_score.csv")
    b41 = dat(next((RES / "B_historical").glob("41-*.dat")))
    b45 = dat(next((RES / "B_historical").glob("45-*.dat")))
    b39 = dat(next((RES / "B_historical").glob("39-*.dat")))
    body, tex = [], []
    for m, lab in [("ANCHOR_WIND2", "Focal owner net"), ("peers_net", "Other four owners' net"),
                   ("total_net", "Fleet net"), ("reserve_deficit", "Reserve shortfall (MWh/day)")]:
        r = ps[("floor_removed", m)]
        body.append(["A reserve floor removed", lab, float(r["mean"]), float(r["low"]), float(r["high"])])
        tex.append(["A: reserve floor removed", lab, f"{float(r['mean']):+,.2f} [{float(r['low']):+,.2f}, {float(r['high']):+,.2f}]"])
    hr = next(r for r in det if r["target"] == "measured reserve shortfall" and r["unit"] == "hour")
    body.append(["A reserve telemetry", "shortfall hours flagged", int(hr["TP"]), int(hr["FP"]), ""])
    tex.append(["A: SOC telemetry screen", "Shortfall hours flagged / false flags", f"{hr['TP']} / {hr['FP']}"])
    base = next(r for r in b41 if r[0] == 0 and r[1] == 0)
    for B in (1, 3, 6):
        r = next(x for x in b41 if x[0] == B and x[1] == 1)
        body.append(["B41 budget", f"B={B}, p=1", r[3], r[2], r[4]])
        tex.append(["B41: budget-aware response", f"$B={B}$ audits/day, audit every alarm",
                    f"gain {r[3]:,.0f} (from {base[3]:,.0f}); audits {r[4]:.2f}"])
    for B in (1, 3, 6):
        for c in (0, 100):
            al = next(x for x in b45 if x[0] == B and x[1] == 0 and x[2] == c)
            un = next(x for x in b45 if x[0] == B and x[1] == 1 and x[2] == c)
            body.append(["B45 design", f"B={B}, audit cost {c}", al[6], un[6], "alarm-only vs uniform objective"])
        a0 = next(x for x in b45 if x[0] == B and x[1] == 0 and x[2] == 0)[6]; u0 = next(x for x in b45 if x[0] == B and x[1] == 1 and x[2] == 0)[6]
        a1 = next(x for x in b45 if x[0] == B and x[1] == 0 and x[2] == 100)[6]; u1 = next(x for x in b45 if x[0] == B and x[1] == 1 and x[2] == 100)[6]
        tex.append(["B45: committed design", f"$B={B}$: alarm-only vs uniform, cost 0 / 100",
                    f"{a0:,.0f} vs {u0:,.0f} / {a1:,.0f} vs {u1:,.0f}"])
    for scr, lab in ((0, "true-weight screen"), (1, "persistence-proxy screen")):
        r = next(x for x in b39 if x[0] == scr and x[1] == 500 and x[2] == 1)
        body.append(["B39 screen", lab, r[3], r[4], ""])
        tex.append(["B39: misspecified screen", f"{lab}, fine \\$500, audit every alarm",
                    f"violating windows {100 * r[3]:.1f}\\%"])
    write("table3_contested", ["source", "item", "v1", "v2", "v3"], body,
          ["Source", "Quantity", "Value (\\$/day unless noted; [paired 95\\% CI])"], tex, "@{}llr@{}")


# ------------------------------------------------------------- Table 4: design comparison
def table4():
    an = json.load(open(RES / "B_exp55/analysis_default_H168_T4.json"))
    body, tex = [], []
    for k, lab in [("aggregate", "Aggregate (original)"), ("agg+end SOC", "+ end-of-window SOC"),
                   ("agg+full SOC", "+ full SOC path"), ("components", "Component meters")]:
        w, d = an["per_week"][k], an["per_window_denominators_analytic"][k]
        cond = d["conditional_mean_power_given_nonzero_shift"]
        body.append([k, w["null_mc"]["mean"], w["power"]["mean"], w["power"]["se"], d["share_nonzero"], cond])
        tex.append([lab, f"{100 * w['null_mc']['mean']:.2f}", f"{100 * w['power']['mean']:.2f}",
                    f"{100 * d['share_nonzero']:.1f}", "--" if cond is None else f"{100 * cond:.1f}"])
    write("table4_design", ["design", "honest_alarm_rate", "discrepancy_alarm_rate_all_windows", "se_over_weeks",
                            "share_windows_shift_visible", "alarm_rate_given_visible_shift"], body,
          ["Observation design", "Honest alarm \\%", "Discrepancy alarm \\%", "Windows with visible shift \\%",
           "Alarm \\% given visible shift"], tex, "@{}lrrrr@{}")


# ------------------------------------------------------------- Table 5: standalone stress test (appendix)
def table5():
    st = rows(RES / "V2_standalone/stress_summary.csv")
    get = lambda sc, d: next(r for r in st if r["scenario"] == sc and r["design"] == d)
    body, tex = [], []
    for sc in dict.fromkeys(r["scenario"] for r in st):
        R, S1, S2 = get(sc, "Random"), get(sc, "Single"), get(sc, "Dual")
        vf = lambda r: "--" if r["verified_fraction"] == "" else f"{float(r['verified_fraction']):.3f}"
        tail = lambda r: f"{float(r['p95_loss']):.0f} / {float(r['worst_loss']):.0f}"
        body.append([sc, R["mean_cost"], S1["mean_cost"], S2["mean_cost"], S1["verified_fraction"], S2["verified_fraction"],
                     S1["p95_loss"], S1["worst_loss"], S2["p95_loss"], S2["worst_loss"]])
        tex.append([sc, f"{float(R['mean_cost']):.2f}", f"{float(S1['mean_cost']):.3f}", f"{float(S2['mean_cost']):.3f}",
                    vf(S1), vf(S2), tail(S1), tail(S2)])
    write("table5_stress", ["scenario", "random_cost", "single_cost", "dual_cost", "single_verified", "dual_verified",
                            "single_p95_loss", "single_worst_loss", "dual_p95_loss", "dual_worst_loss"], body,
          ["Scenario", "Random cost", "Single cost", "Dual cost", "Single verified", "Dual verified",
           "Single p95/worst", "Dual p95/worst"], tex, "@{}lrrrrrrr@{}")


if __name__ == "__main__":
    table1(); table2(); table3(); table4(); table5()
    print("wrote", sorted(p.name for p in HERE.glob("table*")))
