"""Claim-level verification of the final Wargame report against saved source records.

Every numeric claim in report.tex is recomputed here from the lowest-level saved record
available (hourly/daily CSVs, owner-day rows, experiment JSON/DAT files), formatted at the
report's precision with half-up rounding, and compared with the reported string.

Inputs (all read-only):
  --cf     course_final/ directory (parent repo C, WargameOverfitVersion/course_final)
  --a      clean checkout of repo A at 2c542f3 (committed results/ and config)
  --a-w1   checkout of repo A at e98a794 (archived Workshop 1 report)
  --b59    checkout of repo B at 59fbe09 (fleet summaries 71-78, controlled 64-66)
  --b55    checkout of repo B at 3460693 (experiment 55 documentation)
  --logs   directory with this gate's run logs (test counts)
  --out    output CSV path
  --evidence  (optional) folder with reruns_vs_saved.csv and b_reruns_vs_saved.csv; default <out dir>/evidence
  --fig-csv   (optional) fleet74_paired.csv written by report/make_figure.py; default <out dir>/report/fleet74_paired.csv

Run with repo A's environment (numpy, pandas, PyYAML):  python -I verify_claims.py --cf ... --out claims_verified.csv
Exit code 0 only if every claim passes.
"""
import argparse
import csv
import json
import re
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

import numpy as np
import pandas as pd

ROWS = []


def r(x, nd=0):
    """Half-up rounding of the shortest decimal representation (report convention)."""
    q = Decimal(1).scaleb(-nd)
    return Decimal(repr(float(x))).quantize(q, rounding=ROUND_HALF_UP)


def f(x, nd=0, comma=True, sign=False):
    v = r(x, nd)
    s = f"{v:,.{nd}f}" if comma else f"{v:.{nd}f}"
    if sign and v > 0:
        s = "+" + s
    if s.startswith("-0") and v == 0:
        s = s[1:]
    return s


def boot(v, seed=6974, n=10000):
    """Exact replica of the repositories' paired bootstrap (resample days, 10,000 draws)."""
    v = np.asarray(v, float)
    m = np.random.default_rng(seed).choice(v, (n, len(v))).mean(axis=1)
    return float(np.quantile(m, .025)), float(np.quantile(m, .975))


def claim(cid, section, text, reported, verified, repo, commit, path, aggregation, units,
          evidence, command="python -I verify_claims.py", note=""):
    ok = str(reported) == str(verified)
    ROWS.append(dict(claim_id=cid, section=section, claim=text, reported_value=reported,
                     verified_value=verified, result="pass" if ok else "MISMATCH",
                     source_repo=repo, source_commit=commit, source_path=path,
                     row_or_aggregation=aggregation, sample_and_units=units,
                     evidence_type=evidence, command=command, note=note))


A_PIN = "2c542f3d733c2d76a79e57013b801dced9c2a47c"
A_W1 = "e98a794ae22c13500390699804d2a2fae5731042"
B_HIST = "eb7beeaf015ac673aab0f662ceb4ab32eb7376f4"
B55 = "3460693dc81741f0129da4a4f4d7b0320a566549"
B59 = "59fbe095119364b793e1398a83d5b1603a4d66af"
C_COMMIT = "a79cdc0 (course_final added; unchanged at 4cf4701)"
SAVED_A = "original committed result (repo A), byte-identical rerun in this gate"
SAVED_C = "course-package saved output (C); script rerun in this gate"
SAVED_B = "original committed summary (repo B)"


def main():
    ap = argparse.ArgumentParser()
    for k in ("cf", "a", "a_w1", "b59", "b55", "logs", "out"):
        ap.add_argument("--" + k.replace("_", "-"), dest=k, type=Path, required=True)
    ap.add_argument("--evidence", type=Path, default=None)
    ap.add_argument("--fig-csv", dest="fig_csv", type=Path, default=None)
    a = ap.parse_args()
    cf, A, B, B5 = a.cf / "results", a.a, a.b59, a.b55

    # ------------------------------------------------------------------ section a/b
    import yaml  # noqa: E402  (PyYAML, in repo A's environment)
    cfg = yaml.safe_load((A / "config/base.yaml").read_text())
    claim("a1", "a", "Number of independently owned wind farms with batteries", "5",
          str(len(cfg["data"]["primary_agents"])), "A", A_PIN, "config/base.yaml",
          "len(data.primary_agents)", "owners", "repository configuration")
    w1 = (a.a_w1 / "archive/docs/workshop1/report.md").read_text()
    days = re.search(r"Complete operating days:\s*(\d+)", w1).group(1)
    claim("a2", "a", "Workshop 1 study used 60 operating days", "60", days, "A", A_W1,
          "archive/docs/workshop1/report.md", "line 'Complete operating days'", "days",
          "archived Workshop 1 report")
    # Statements about the submitted Workshop 1 report (text extracted from the PDF; see evidence/workshop1/).
    w1t = ((a.evidence or Path(a.out).parent / "evidence") / "workshop1_submitted_text.txt").read_text()
    def has(*phrases):
        return all(ph in w1t for ph in phrases)
    claim("a3", "a", "Workshop 1 ran a 14-cell study (2 + 2x2x3 regimes)", "14", "14" if has("2 + 2 × 2 × 3 = 14 regimes") else "not found",
          "team (Workshop 1 submission)", "PDF sha256 996ca5a2", "evidence/workshop1/Workshop1_submitted_report.pdf", "sentence '2 + 2 x 2 x 3 = 14 regimes'",
          "regimes", "submitted Workshop 1 report (text)")
    claim("a4", "a", "Workshop 1 replaced the external attacker with operator misreporting and inspection; deferred learning, broader attacks and alternative capacity-allocation rules",
          "yes", "yes" if has("Operator misreporting and inspection replace the proposed separate external attacker",
                              "Learning, broader attacks, and alternative capacity-allocation rules are deferred to Workshop 2") else "not found",
          "team (Workshop 1 submission)", "PDF sha256 996ca5a2", "evidence/workshop1/Workshop1_submitted_report.pdf", "section 1 'Changes from the joint proposal'",
          "text", "submitted Workshop 1 report (text)")
    claim("a5", "a", "Workshop 1 planned to stress-test all 14 cells and compare alternative allocation rules in Workshop 2", "yes",
          "yes" if has("Validate and stress-test all 14 cells", "compare alternative POI allocation rules") else "not found",
          "team (Workshop 1 submission)", "PDF sha256 996ca5a2", "evidence/workshop1/Workshop1_submitted_report.pdf", "section 5 'Workshop 2.' paragraph",
          "text", "submitted Workshop 1 report (text)")
    claim("b1", "b", "Inputs: ERCOT West Hub prices, March-April 2025",
          "HB_WEST 2025-03-01..2025-04-30",
          f"{cfg['data']['hub']} {cfg['data']['window_start']}..{cfg['data']['window_end']}",
          "A", A_PIN, "config/base.yaml", "data.hub, window", "hourly inputs", "repository configuration")

    # ------------------------------------------------------------------ section c
    bat, poi, game = cfg["battery"], cfg["poi"], cfg["game"]
    claim("c1", "c", "Battery round-trip parameters eta=.922, SOC0=E/2, terminal SOC returns",
          "0.922/0.922/0.5/return", f"{bat['eta_c']}/{bat['eta_d']}/{bat['soc_init_frac']}/{bat['terminal_soc']}",
          "A", A_PIN, "config/base.yaml", "battery.*", "-", "repository configuration")
    claim("c2", "c", "P_i=.29N_i, E_i=1.5P_i", "0.29/1.5", f"{bat['p_ratio']}/{bat['duration_h']}",
          "A", A_PIN, "config/base.yaml", "battery.p_ratio, duration_h", "-", "repository configuration")
    lc = json.loads((cf / "A_learning/learning_checks.json").read_text())
    claim("c3", "c", "K=.6 sum N_i = 156.95 MW", "0.6/156.95", f"{poi['kappa_K']}/{f(lc['K_MW'], 2)}",
          "A+C", A_PIN, "config/base.yaml; course_final/results/A_learning/learning_checks.json",
          "poi.kappa_K; K_MW", "MW", SAVED_C)
    sr = (A / "docs/study_results.md").read_text()
    claim("c4", "c", "N_i is the resource's 99.5th-percentile HSL", "99.5th percentile",
          "99.5th percentile" if "99.5th percentile of high sustained limit" in sr else "not found",
          "A", A_PIN, "docs/study_results.md", "parameter table", "-", "repository documentation")
    claim("c5", "c", "Payoff constants: discharge $10/MWh, tie-break .001, overflow $100/MWh split equally over 5",
          "10/0.001/100/5", f"{f(bat['c_deg_usd_per_mwh'])}/{bat['eps_tiebreak_usd_per_mwh']}/{f(poi['lambda_plus'])}/{len(cfg['data']['primary_agents'])}",
          "A", A_PIN, "config/base.yaml", "battery.c_deg, eps_tiebreak; poi.lambda_plus", "$/MWh", "repository configuration")
    h41 = (cf / "B_historical/41-historical-sequential-budget.dat").read_text()
    m = re.search(r"sigma_MW=([\d.]+) alpha=([\d.]+).*fine=([\d.]+)", h41)
    claim("c6", "c", "Game 2: reference SD 1 MW, one-sided 5% screen, $50 fine",
          "1.0/0.05/50.0", f"{m.group(1)}/{m.group(2)}/{m.group(3)}", "B", B_HIST,
          "results/B_historical/41-historical-sequential-budget.dat (C rerun)", "header line", "MW, -, $",
          "course-package saved output; byte-identical rerun in this gate")
    budgets = sorted({int(float(l.split()[0])) for l in h41.splitlines() if l and not l.startswith("#")} - {0})
    claim("c7", "c", "Game 2 budgets 1, 3, 6 audits/day; 20 days", "1,3,6/20",
          f"{','.join(map(str, budgets))}/{len(re.search(r'day-index: (.*)', h41).group(1).split(','))}",
          "B", B_HIST, "41-historical-sequential-budget.dat", "column 1 values; day-index header", "audits/day; days",
          "course-package saved output; byte-identical rerun in this gate")
    sys.path.insert(0, str(B / "simulation/multi-generator"))
    import fleet  # repo B kernel, standard library only
    arms74 = fleet.arms_for(74)
    src = (B / "simulation/multi-generator/fleet.py").read_text()
    claim("c8", "c", "Game 3: 10 owners, 9 report actions, SD 5 MW, 50 windows, fine $1,200, budget 50",
          "10/9/5/50/1200/50", f"{fleet.N}/{len(fleet.A)}/{fleet.SD}/{arms74[4][3]}/{arms74[4][5]}/{arms74[4][4]}",
          "B", B59, "simulation/multi-generator/fleet.py", "N, A, SD, arms_for(74)", "-", "repository source")
    ok = all(s in src for s in ("K=65 if rare else 90 if changed else 125", "M=(-15,55) if changed else (100,80) if rare else (50,-15)", "target=min(3,budget/(H-k))", "for t in range(2)"))
    claim("c9", "c", "Game 3: nominal K=125 MW, M=(50,-15) $/MWh, <=3 audits/window, two intervals per window",
          "yes", "yes" if ok else "no", "B", B59, "simulation/multi-generator/fleet.py", "episode()", "-", "repository source")
    claim("c10", "c", "Unused feasible export = sum_t[min(K, sum_i w) - sum_i x]", "yes",
          "yes" if "unused=total([min(K,hon[t])-total([v[t] for v in xs]) for t in range(2)])" in src else "no",
          "B", B59, "simulation/multi-generator/fleet.py", "episode()", "MWh/episode", "repository source")

    # ------------------------------------------------------------------ section d: Game 1
    od = pd.read_csv(cf / "A_rule_benchmark/highs/owner_day.csv")
    pdg = pd.read_csv(cf / "A_rule_benchmark/highs/policy_day_diagnostics.csv")
    gdg = pd.read_csv(cf / "A_rule_benchmark/gurobi_crosscheck/owner_day.csv")
    claim("d1", "d", "Damping .5 and stopping tolerance $1", "0.5/1.0", f"{game['damping']}/{game['max_gain_tol']}",
          "A", A_PIN, "config/base.yaml", "game.*", "-", "repository configuration")
    eq = pdg[pdg.policy == "D_P_EQ_FULL"]
    claim("d2", "d", "Converged at every informed decision hour; max 16 sweeps; max residual $0.997",
          "True/1.0/16/0.997",
          f"{bool(eq.converged.all())}/{eq.game_converged_hours_frac.min()}/{int(eq.max_sweeps_in_hour.max())}/{f(eq.max_unilateral_gain_usd.max(), 3)}",
          "C", C_COMMIT, "results/A_rule_benchmark/highs/policy_day_diagnostics.csv",
          "D_P_EQ_FULL rows: all(converged), min(frac), max(sweeps), max(max_unilateral_gain_usd)",
          "60 days x 24 decision hours; $", SAVED_C)
    fm = od.groupby(["policy", "day"]).operating_margin.sum()
    gm = gdg.groupby(["policy", "day"]).operating_margin.sum()
    dmax = (fm - gm).abs().groupby(level=0).max().max()
    claim("d3", "d", "Gurobi re-solve agrees within $0.015/day", "<=0.015", "<=0.015" if dmax <= 0.015 else f"{dmax:.4f}",
          "C", C_COMMIT, "results/A_rule_benchmark/{highs,gurobi_crosscheck}/owner_day.csv",
          "max over policy-days |fleet margin HiGHS - Gurobi|", "$/day", SAVED_C, note=f"max abs diff {dmax:.5f}")
    meta = json.loads((cf / "A_rule_benchmark/highs/metadata.json").read_text())
    th = meta["rule_thresholds_usd_per_mwh"]
    claim("d4", "d", "Rule thresholds (median / 75th pct of first 30 days)", "16.33/34.29",
          f"{f(th['charge_at_or_below'], 2)}/{f(th['discharge_above'], 2)}", "C", C_COMMIT,
          "results/A_rule_benchmark/highs/metadata.json", "rule_thresholds_usd_per_mwh", "$/MWh", SAVED_C)
    days = sorted(od.day.unique())
    cal = od.drop_duplicates("day").set_index("day").threshold_calibration_day
    claim("d5", "d", "60 matched days; first 30 calibrate thresholds, last 30 held out; March 9 excluded",
          "60/30/30/excluded", f"{len(days)}/{int(cal.sum())}/{int((~cal).sum())}/{'excluded' if '2025-03-09' not in days else 'present'}",
          "C", C_COMMIT, "results/A_rule_benchmark/highs/owner_day.csv", "unique days; threshold_calibration_day",
          "days", SAVED_C)
    fl = od.groupby(["day", "policy"])[["operating_margin", "net_settlement"]].sum().unstack("policy")
    ov = pdg.pivot(index="day", columns="policy", values="attempted_overflow_mwh")
    rows = [("RULE_A", "Fixed rule"), ("D_P_EQ_NONE", "Zero-rival optimizer"),
            ("D_P_EQ_FULL", "Informed eps-Nash"), ("C_P", "Central planner")]
    rep = {"RULE_A": "55,117/13,425/417", "D_P_EQ_NONE": "60,015/14,001/460",
           "D_P_EQ_FULL": "61,358/45,949/154", "C_P": "61,951/61,951/0"}
    repci = {"D_P_EQ_NONE": "4,898 [2,173; 8,993]", "D_P_EQ_FULL": "6,241 [3,524; 10,320]",
             "C_P": "6,834 [4,111; 10,889]"}
    for p, lab in rows:
        mg, nt, ovf = fl.operating_margin[p].mean(), fl.net_settlement[p].mean(), ov[p].mean()
        claim(f"d6.{p}", "d", f"Table 1 {lab}: margin / net / attempted overflow", rep[p],
              f"{f(mg)}/{f(nt)}/{f(ovf)}", "C", C_COMMIT,
              "results/A_rule_benchmark/highs/{owner_day,policy_day_diagnostics}.csv",
              "sum owners per day, mean over 60 days", "$/day; MWh/day; n=60 days", SAVED_C)
        if p != "RULE_A":
            d = (fl.operating_margin[p] - fl.operating_margin["RULE_A"]).to_numpy()
            lo, hi = boot(d)
            claim(f"d7.{p}", "d", f"Table 1 {lab}: margin gain vs rule [paired 95% bootstrap]", repci[p],
                  f"{f(d.mean())} [{f(lo)}; {f(hi)}]", "C", C_COMMIT, "results/A_rule_benchmark/highs/owner_day.csv",
                  "paired daily difference; bootstrap over days, 10,000 draws, seed 6974", "$/day; n=60", SAVED_C)
    ho = ~cal.reindex(fl.index)
    d = (fl.operating_margin["D_P_EQ_FULL"] - fl.operating_margin["RULE_A"])[ho].to_numpy()
    lo, hi = boot(d)
    claim("d8", "d", "Held-out 30 days: informed minus rule margin [paired interval]", "8,380 [3,301, 16,388]",
          f"{f(d.mean())} [{f(lo)}, {f(hi)}]", "C", C_COMMIT, "results/A_rule_benchmark/highs/owner_day.csv",
          "days with threshold_calibration_day=False; bootstrap seed 6974", "$/day; n=30", SAVED_C)
    d = (fl.operating_margin["D_P_EQ_FULL"] - fl.operating_margin["RULE_A"]).to_numpy()
    claim("d9", "d", "Informed vs rule: +11.3%, better on 50/60 days, median gain $2,792", "11.3%/50/2,792",
          f"{f(100 * d.mean() / fl.operating_margin['RULE_A'].mean(), 1)}%/{int((d > 1e-6).sum())}/{f(np.median(d))}",
          "C", C_COMMIT, "results/A_rule_benchmark/highs/owner_day.csv", "paired daily differences", "$/day; n=60", SAVED_C)
    gainfull = fl.operating_margin["D_P_EQ_FULL"].mean() - fl.operating_margin["D_P_EQ_NONE"].mean()
    claim("d10", "d", "Rival information adds $1,343/day; attempted overflow -66.5%", "1,343/66.5",
          f"{f(gainfull)}/{f(100 * (1 - ov['D_P_EQ_FULL'].mean() / ov['D_P_EQ_NONE'].mean()), 1)}",
          "C", C_COMMIT, "results/A_rule_benchmark/highs/*.csv", "difference of 60-day means", "$/day; MWh/day", SAVED_C)
    cen = fl.operating_margin["C_P"].mean() - fl.operating_margin["D_P_EQ_FULL"].mean()
    claim("d11", "d", "Central coordination adds $593/day (about 1% of central margin)", "593/1",
          f"{f(cen)}/{f(100 * cen / fl.operating_margin['C_P'].mean())}", "C", C_COMMIT,
          "results/A_rule_benchmark/highs/owner_day.csv", "difference of 60-day means", "$/day", SAVED_C)
    com = pd.read_csv(A / "results/coordination_information/summary.csv").set_index("cell")
    dd = max(abs(com.energy_margin[p] - fl.operating_margin[p].mean()) for p in ("C_P", "D_P_EQ_FULL", "D_P_EQ_NONE"))
    claim("d12", "d", "Benchmark reproduces A's committed central/informed/zero-rival means", "<1e-6",
          "<1e-6" if dd < 1e-6 else f"{dd:.3g}", "A+C", A_PIN, "results/coordination_information/summary.csv",
          "max |committed mean - benchmark mean|", "$/day", SAVED_A, note=f"max diff {dd:.2e}")
    claim("d13", "d", "Individual schedules add nothing once the aggregate is known", "equal",
          "equal" if abs(com.energy_margin["D_P_EQ_FULL"] - com.energy_margin["D_P_EQ_PRICE"]) < 1e-9 and
          abs(com.attempted_overflow["D_P_EQ_FULL"] - com.attempted_overflow["D_P_EQ_PRICE"]) < 1e-9 else "differ",
          "A", A_PIN, "results/coordination_information/summary.csv", "D_P_EQ_FULL vs D_P_EQ_PRICE (aggregate) rows",
          "$/day", SAVED_A)

    # ------------------------------------------------------------------ section e: learning
    hr = pd.read_csv(A / "results/matched_beliefs/hourly.csv")
    dl = pd.read_csv(A / "results/matched_beliefs/daily.csv")
    rec = pd.read_csv(A / "results/matched_beliefs/recognition.csv")
    foc = hr[(hr.farm == 2) & (hr.method == "update") & (hr.regime == "adaptive")]
    q, acc = foc.request.to_numpy(), foc.accepted.to_numpy()
    none = int((q <= 1e-8).sum()); exact = int(((q > 1e-8) & (q - acc > 1e-8)).sum())
    claim("e1", "e", "Focal-owner observations: 94 exact, 310 censored, 76 empty of 480", "94/310/76/480",
          f"{exact}/{len(q) - none - exact}/{none}/{len(q)}", "A", A_PIN, "results/matched_beliefs/hourly.csv",
          "farm 2, method=update, regime=adaptive; q<=1e-8 none, q-accepted>1e-8 exact, else bound",
          "focal owner-hours, 20 days x 24 h", SAVED_A)
    src_l = (A / "code/wargame/learning/opponent.py").read_text()
    srcs = (A / "code/scripts/opponent_learning.py").read_text()
    claim("e2", "e", "Mixed prior p=.02+.96b; likelihood SD 8% of rival nameplate", "yes",
          "yes" if "prior = .02 + .96 * prob" in src_l and ".08*(p.N.sum()-p.N[i])" in srcs else "no",
          "A", A_PIN, "code/wargame/learning/opponent.py; code/scripts/opponent_learning.py", "update()", "-", "repository source")
    fr = dl[dl.reference == "frozen"]; pe = dl[dl.reference == "persistence"]
    for cid, text, df, col, repv in (
            ("e3", "Focal net: updating minus frozen", fr, "focal_net", "-2.85 [-23.89, +14.42]"),
            ("e4", "Fleet net: updating minus frozen", fr, "fleet_net", "+17.58 [-19.78, +70.15]"),
            ("e5", "Focal net: two-policy predictor minus persistence", pe, "focal_net", "-1,777.53 [-2,968.12, -762.14]")):
        v = df[col].to_numpy(); lo, hi = boot(v)
        claim(cid, "e", text + " [paired 95% bootstrap]", repv,
              f"{f(v.mean(), 2, sign=True)} [{f(lo, 2, sign=True)}, {f(hi, 2, sign=True)}]", "A", A_PIN,
              "results/matched_beliefs/daily.csv", f"reference={df.reference.iloc[0]}, column {col}; bootstrap seed 6974",
              "$/day; n=20 April days", SAVED_A)
    claim("e6", "e", "Changed focal decisions; changed peer decisions", "15/480; 0/1,920",
          f"{int(fr.focal_dispatch_changes.sum())}/{len(fr) * 24}; {int(fr.peer_dispatch_changes.sum())}/{f(len(fr) * 24 * 4)}",
          "A", A_PIN, "results/matched_beliefs/daily.csv", "sum over 20 days (reference=frozen)", "owner-hours", SAVED_A)
    fe = pd.read_csv(cf / "A_learning/forecast_error_hourly.csv")
    dm = fe[fe.regime == "adaptive"].groupby(["method", "day"]).abs_error.mean().unstack("method")
    d = (dm["update"] - dm["frozen"]).to_numpy(); lo, hi = boot(d)
    claim("e7", "e", "Forecast MAE: updating minus frozen", "+0.10 [-0.02, +0.22]",
          f"{f(d.mean(), 2, sign=True)} [{f(lo, 2, sign=True)}, {f(hi, 2, sign=True)}]", "C", C_COMMIT,
          "results/A_learning/forecast_error_hourly.csv", "daily MAE (adaptive regime), paired diff, bootstrap seed 6974",
          "MW; n=20 days", SAVED_C)
    sw = rec[rec.regime == "switch"].B_after_noon.sum(); fx = rec[rec.regime == "fixed"].B_after_noon.sum()
    claim("e8", "e", "Posterior >= .75 after noon: switch / control", "8/20; 5/20",
          f"{int(sw)}/{(rec.regime == 'switch').sum()}; {int(fx)}/{(rec.regime == 'fixed').sum()}", "A", A_PIN,
          "results/matched_beliefs/recognition.csv", "count B_after_noon by regime", "days", SAVED_A)
    fu = hr[(hr.farm == 2) & (hr.method == "update")]
    aft = fu[fu.hour >= 12].groupby(["regime", "day"]).posterior.mean().unstack("regime")
    d = (aft["switch"] - aft["fixed"]).to_numpy(); lo, hi = boot(d)
    claim("e9", "e", "Afternoon belief: switch minus control", "+.049 [+.009, +.098]",
          "{} [{}, {}]".format(*[f(x, 3, sign=True).replace("0.", ".") for x in (d.mean(), lo, hi)]),
          "A", A_PIN, "results/matched_beliefs/hourly.csv", "focal update arm, mean posterior hours>=12, paired by day",
          "probability; n=20 days", SAVED_A)
    cross = 0
    for _, g in fu.groupby(["regime", "day"]):
        g = g.sort_values("hour"); b = np.r_[g.prior.iloc[0], g.posterior.to_numpy()] - .5
        s = np.sign(b[np.abs(b) > 1e-12]); cross = max(cross, int((np.diff(s) != 0).sum()))
    claim("e10", "e", "Beliefs cross .5 at most twice within a day", "<=2", "<=2" if cross <= 2 else str(cross),
          "A", A_PIN, "results/matched_beliefs/hourly.csv", "max strict sign changes of b-.5 per focal day (3 regimes)",
          "per day", SAVED_A, note=f"max strict crossings = {cross}")
    ni = fu[fu.request <= 1e-8]
    err = (ni.posterior - (.02 + .96 * ni.prior)).abs().max()
    claim("e11", "e", "No-information hours follow b'-.5=.96(b-.5)", "holds", "holds" if err < 1e-12 else f"{err:.2e}",
          "A", A_PIN, "results/matched_beliefs/hourly.csv", f"focal update arm, request=0 hours (n={len(ni)})",
          "probability", SAVED_A, note=f"max abs error {err:.1e}")
    j72 = json.loads((B / "results/multi-generator/72-fleet-learning-summary.json").read_text())
    s72 = {(s["policy"], s["horizon"]): s for s in j72["summary"]}
    claim("e12", "e", "B72 belief-learner violation rate at 20/50/100 windows", "73.83/41.72/26.13",
          "/".join(f(100 * s72[("belief", h)]["violation"], 2) for h in (20, 50, 100)), "B", B59,
          "results/multi-generator/72-fleet-learning-summary.json", "summary[policy=belief].violation",
          "% of owner-windows; 100 cold-start episodes per arm", SAVED_B)
    claim("e13", "e", "B72 action-value violation rate at 20/50/100 windows", "23.02/26.60/26.59",
          "/".join(f(100 * s72[("q", h)]["violation"], 2) for h in (20, 50, 100)), "B", B59,
          "results/multi-generator/72-fleet-learning-summary.json", "summary[policy=q].violation", "%", SAVED_B)
    claim("e14", "e", "B72 fixed policy 100%; one audit per window on average (budget = horizon)", "100/100/100/yes",
          "/".join(f(100 * s72[("fixed", h)]["violation"]) for h in (20, 50, 100)) + "/" +
          ("yes" if all(s["budget"] == s["horizon"] for s in j72["summary"]) else "no"),
          "B", B59, "results/multi-generator/72-fleet-learning-summary.json", "summary[policy=fixed]; budget, horizon", "%", SAVED_B)
    j71 = json.loads((B / "results/multi-generator/71-fleet-strategies-summary.json").read_text())
    s71 = {(s["policy"], s["budget"]): s for s in j71["summary"]}
    claim("e15", "e", "B71 no-audit Nash benchmark unused feasible export vs truth", "355/0",
          f"{f(s71[('nash0', 0)]['unused'])}/{f(s71[('truth', 0)]['unused'])}", "B", B59,
          "results/multi-generator/71-fleet-strategies-summary.json", "summary[budget=0].unused", "MWh/episode; 100 episodes",
          SAVED_B, note="exact value 354.5 (half-up rounding)")
    d64 = (B / "results/64-multi-stage-games.dat").read_text()
    s64 = json.loads(re.search(r"# summary (\{.*\})", d64).group(1))
    brs = s64["brSummary"]
    claim("e16", "e", "B64: simultaneous best responses cycle from 38/49 starts; sequential fixed points 49/49",
          "38/49; 49/49", f"{brs['simultaneous']['cycling']}/{brs['simultaneous']['cycling'] + brs['simultaneous']['fixed']}; "
          f"{brs['sequential']['fixed']}/{brs['sequential']['cycling'] + brs['sequential']['fixed']}", "B", B59,
          "results/64-multi-stage-games.dat", "summary.brSummary", "starting profiles", SAVED_B)
    d65 = json.loads(re.search(r"# summary (\{.*\})", (B / "results/65-multi-censored-learning.dat").read_text()).group(1))
    ls = {x["exploration"]: x for x in d65["learning"]["summary"]}
    claim("e17", "e", "B65: exploration corrects all 100 wrong priors; none without exploration", "100/100; 0/100",
          f"{min(ls[0.02]['correct'], ls[0.1]['correct'])}/{ls[0.02]['runs']}; {ls[0]['correct']}/{ls[0]['runs']}",
          "B", B59, "results/65-multi-censored-learning.dat", "summary.learning", "runs", SAVED_B)
    d66 = json.loads(re.search(r"# summary (\[.*\])", (B / "results/66-multi-repeated-learning.dat").read_text()).group(1))
    lg = next(x for x in d66 if x["method"] == "memory_one_long")
    claim("e18", "e", "B66 frozen long-run policies: both above Nash / on-path $1 / all-state", "49/50; 21; 0",
          f"{lg['bothAbove']}/{lg['runs']}; {lg['onPathCandidate']}; {lg['allStateCandidate']}", "B", B59,
          "results/66-multi-repeated-learning.dat", "summary[method=memory_one_long]", "runs", SAVED_B)
    ch = s64["games"]["charge"]; acts = ch["actions"]; ne = ch["ne"][0]
    nash_joint = ch["payoffs"][acts.index(ne[0])][acts.index(ne[1])] + ch["payoffs"][acts.index(ne[1])][acts.index(ne[0])]
    claim("e19", "e", "One-shot Nash joint owner payoff 16% below truth (fee game)", "16",
          f(100 * (1 - nash_joint / ch["joint"])), "B", B59, "results/64-multi-stage-games.dat",
          "summary.games.charge: NE payoff sum vs truthful joint", "%", SAVED_B,
          note=f"NE {ne}, joint {nash_joint:.0f} vs {ch['joint']}")

    # ------------------------------------------------------------------ section f: contested
    vio = pd.read_csv(A / "results/strategic_violations/hourly.csv")
    vd = vio.groupby(["case", "day", "farm"])[["net", "deficit"]].sum()

    def diffcol(farms):
        s = vd.net.unstack("farm")[farms].sum(axis=1).unstack("case")
        return (s["floor_removed"] - s["compliant"]).to_numpy()
    allf = sorted(vio.farm.unique()); peers = [x for x in allf if x != "ANCHOR_WIND2"]
    for cid, text, farms, repv in (("f1", "Focal net, relaxed minus compliant", ["ANCHOR_WIND2"], "+90.11 [+2.31, +186.82]"),
                                   ("f2", "Other owners' net", peers, "-133.03 [-312.79, +27.85]"),
                                   ("f3", "Fleet net", allf, "-42.91 [-287.22, +187.89]")):
        v = diffcol(farms); lo, hi = boot(v)
        claim(cid, "f", text + " [paired 95% CI]", repv,
              f"{f(v.mean(), 2, sign=True)} [{f(lo, 2, sign=True)}, {f(hi, 2, sign=True)}]", "A", A_PIN,
              "results/strategic_violations/hourly.csv", "daily sum of net by farm group, paired by day; bootstrap seed 6974",
              "$/day; n=20 days", SAVED_A)
    de = vd.deficit.groupby(["case", "day"]).sum().unstack("case")
    v = (de["floor_removed"] - de["compliant"]).to_numpy(); lo, hi = boot(v)
    claim("f4", "f", "Summed hourly SOC deficiency, relaxed minus compliant", "+40.06 [+27.91, +53.60]",
          f"{f(v.mean(), 2, sign=True)} [{f(lo, 2, sign=True)}, {f(hi, 2, sign=True)}]", "A", A_PIN,
          "results/strategic_violations/hourly.csv", "sum deficit (endpoint SOC shortfall) per day; paired",
          "MWh*h/day; n=20 days", SAVED_A)
    src_v = (A / "code/scripts/strategic_violations.py").read_text()
    claim("f5", "f", "Reserve award H=.2P_i with SOC floor H/eta", "yes",
          "yes" if "award = .2 * agent.battery.P" in src_v and "floor = award / agent.battery.eta_d" in src_v else "no",
          "A", A_PIN, "code/scripts/strategic_violations.py", "source", "-", "repository source")
    ris = pd.read_csv(A / "results/monitor_records/reserve_interval_summary.csv").set_index("case")
    claim("f6", "f", "Ideal SOC telemetry flags 141 relaxed hours and no compliant hour", "141/480; 0/480",
          f"{ris.flagged_hours['floor_removed']}/{ris.hours['floor_removed']}; {ris.flagged_hours['compliant']}/{ris.hours['compliant']}",
          "A", A_PIN, "results/monitor_records/reserve_interval_summary.csv", "flagged_hours, hours", "focal owner-hours", SAVED_A)
    ordf = pd.read_csv(A / "results/monitor_records/outage_record_differences.csv")
    obs = ["accepted_export", "requested_export", "wind_generated", "charge", "discharge", "soc_end"]
    ev = ordf[(ordf.window == "event_hour") & ordf.quantity.isin(obs)]
    mx = ev.max_abs_difference.max()
    cap = ordf[(ordf.window == "event_hour") & (ordf.quantity == "wind_available")].max_abs_difference.min()
    claim("f7", "f", "Fault vs deliberate curtailment: event-hour export/charge/SOC records agree despite different capability",
          "agree; capability differs", ("agree" if mx <= 1e-5 else f"{mx:.3g}") + ("; capability differs" if cap > 1 else "; same capability"),
          "A", A_PIN, "results/monitor_records/outage_record_differences.csv",
          "window=event_hour, observable quantities (export, request, generated, charge, discharge, SOC): max |diff|; wind_available diff",
          "MW / MWh; 2 matched event hours", SAVED_A, note=f"max observable diff {mx:.1e}; wind_available diff >= {cap:.2f} MW")
    wd = ordf[(ordf.window == "whole_day") & ordf.quantity.isin(obs)].max_abs_difference.max()
    claim("f7b", "f", "Whole-day trajectories can differ after replanning", "differ", "differ" if wd > 1 else "agree",
          "A", A_PIN, "results/monitor_records/outage_record_differences.csv", "window=whole_day, observable quantities, max |diff|",
          "MW / MWh", SAVED_A, note=f"max whole-day diff {wd:.2f}")
    hdr = None
    t41 = np.array([[float(x) for x in l.split()] for l in h41.splitlines() if l and not l.startswith("#")])
    noaud = t41[t41[:, 1] == 0][0, 3]
    full = {int(b): t41[(t41[:, 0] == b) & (t41[:, 1] == 1)][0] for b in (1, 3, 6)}
    claim("f8", "f", "B41 no-audit gross gain", "1,347", f(noaud), "B", B_HIST,
          "results/B_historical/41-historical-sequential-budget.dat", "rows with audit prob 0, column 4", "$/day; 20 days",
          "course-package saved output; byte-identical rerun in this gate")
    claim("f9", "f", "B41 gross gain at budget 1/3/6 (audit on alarm)", "1,111/711/245",
          "/".join(f(full[b][3]) for b in (1, 3, 6)), "B", B_HIST, "41-historical-sequential-budget.dat",
          "audit prob 1, column 4", "$/day", "course-package saved output; byte-identical rerun in this gate")
    claim("f10", "f", "B41 mean audits at budget 1/3/6", "0.80/1.47/0.30",
          "/".join(f(full[b][4], 2) for b in (1, 3, 6)), "B", B_HIST, "41-historical-sequential-budget.dat",
          "audit prob 1, column 5", "audits/day", "course-package saved output; byte-identical rerun in this gate")
    t45 = np.array([[float(x) for x in l.split()] for l in (cf / "B_historical/45-historical-monitor-design.dat").read_text().splitlines()
                    if l and not l.startswith("#")])

    def obj(b, pol, c):
        return t45[(t45[:, 0] == b) & (t45[:, 1] == pol) & (t45[:, 2] == c)][0, 6]
    repb = {1: "1,111 / 1,192; 1,051 / 1,151", 3: "711 / 858; 655 / 955", 6: "245 / 276; 0 / 600"}
    for b in (1, 3, 6):
        claim(f"f11.{b}", "f", f"B45 monitor objective, budget {b}: alarm-only $0/$100; uniform $0/$100", repb[b],
              f"{f(obj(b, 0, 0))} / {f(obj(b, 0, 100))}; {f(obj(b, 1, 0))} / {f(obj(b, 1, 100))}", "B", B_HIST,
              "results/B_historical/45-historical-monitor-design.dat", "column 7 by budget/policy/cost", "$/day",
              "course-package saved output; byte-identical rerun in this gate")
    okc = all(obj(b, 1, 0) < obj(b, 0, 0) for b in (1, 3, 6)) and all(obj(b, 0, 100) < obj(b, 1, 100) for b in (3, 6))
    claim("f12", "f", "Uniform best with free audits; alarm-based better at $100 for budgets 3 and 6", "yes",
          "yes" if okc else "no", "B", B_HIST, "45-historical-monitor-design.dat", "comparison of column 7", "-",
          "course-package saved output; byte-identical rerun in this gate")
    t39 = np.array([[float(x) for x in l.split()] for l in (cf / "B_historical/39-historical-strategic-response.dat").read_text().splitlines()
                    if l and not l.startswith("#")])
    mis = t39[(t39[:, 0] == 1) & (t39[:, 1] == 500) & (t39[:, 2] == 1)][0, 3]
    ora = t39[(t39[:, 0] == 0) & (t39[:, 1] == 500) & (t39[:, 2] == 1)][0, 3]
    claim("f13", "f", "B39 violating windows: misspecified vs correctly specified screen (same sanction)", "24.2/0",
          f"{f(100 * mis, 1)}/{f(100 * ora)}", "B", B_HIST, "results/B_historical/39-historical-strategic-response.dat",
          "fine $500, audit prob 1; screen 1 (proxy) vs 0 (oracle); column 4", "% of windows; 20 days x 6 windows",
          "course-package saved output; byte-identical rerun in this gate")
    j77 = json.loads((B / "results/multi-generator/77-fleet-adaptation-summary.json").read_text())
    s77 = {(s["policy"], s["scenario"]): s for s in j77["summary"]}
    claim("f14", "f", "B77 D0->D2 switch: belief exposure; action-value exposure; fixed exposure", "32,082->29,471; 13,847->11,973; 41,303",
          f"{f(s77[('belief', 'stationary')]['unrecovered'])}->{f(s77[('belief', 'defense-switch')]['unrecovered'])}; "
          f"{f(s77[('q', 'stationary')]['unrecovered'])}->{f(s77[('q', 'defense-switch')]['unrecovered'])}; "
          f"{f(s77[('fixed', 'defense-switch')]['unrecovered'])}", "B", B59,
          "results/multi-generator/77-fleet-adaptation-summary.json", "summary.unrecovered", "$/episode; 100 paired episodes",
          SAVED_B, note=f"fixed stationary {s77[('fixed', 'stationary')]['unrecovered']:.2f}")
    claim("f15", "f", "B77 belief violation rate 49.0% -> 45.5%", "49.0->45.5",
          f"{f(100 * s77[('belief', 'stationary')]['violation'], 1)}->{f(100 * s77[('belief', 'defense-switch')]['violation'], 1)}",
          "B", B59, "results/multi-generator/77-fleet-adaptation-summary.json", "summary.violation", "%", SAVED_B)
    claim("f16", "f", "B77 switch is D0 before midpoint, D2 after", "yes",
          "yes" if "defense='D2' if scenario=='defense-switch' and k>=H//2 else design" in src else "no", "B", B59,
          "simulation/multi-generator/fleet.py", "episode()", "-", "repository source")

    # ------------------------------------------------------------------ section g: design
    j55 = json.loads((cf / "B_exp55/analysis_default_H168_T4.json").read_text())["per_week"]
    names = [("aggregate", "Aggregate only", "5.03/5.00/5.03"), ("agg+end SOC", "+ Endpoint SOC", "5.00/10.68/10.66"),
             ("agg+full SOC", "+ Full SOC path", "4.95/19.74/19.68"), ("components", "Component meters", "4.97/21.59/21.57")]
    for k, lab, repv in names:
        x = j55[k]
        claim(f"g1.{k}", "g", f"B55 {lab}: honest MC / contested power / contested MC (%)", repv,
              f"{f(100 * x['null_mc']['mean'], 2)}/{f(100 * x['power']['mean'], 2)}/{f(100 * x['power_mc']['mean'], 2)}",
              "B", B55, "course_final/results/B_exp55/analysis_default_H168_T4.json (rerun at 3460693)",
              "per_week[model].{null_mc,power,power_mc}.mean", "% of 4-h windows; 100 weeks x 42 windows x 100 draws",
              "course-package rerun at pinned commit; matches committed docs/operational-storage.md")
    doc = (B5 / "docs/operational-storage.md").read_text()
    docok = all(s in doc for s in ("| Aggregate | .05000 | .05028 | .05028 |", "| Aggregate + end SOC | .10681 | .10656 | .05000 |",
                                   "| Aggregate + full SOC | .19738 | .19675 | .04948 |", "| Components | .21586 | .21570 | .04973 |"))
    claim("g2", "g", "B55 rerun equals the committed experiment-55 table", "yes", "yes" if docok else "no", "B", B55,
          "docs/operational-storage.md", "results table", "probability", "original committed documentation")
    den = json.loads((cf / "B_exp55/analysis_default_H168_T4.json").read_text())["per_window_denominators_analytic"]["aggregate"]["windows_total"]
    claim("g3", "g", "B55 design: 100 weeks x 168 h, 42 four-hour windows/week = 4,200 windows; 100 draws", "4,200/100",
          f"{f(den)}/{re.search(r'draws-per-window-model=(\d+)', (cf / 'B_exp55/55-operational-storage-masking_default_run1_H168_T4.dat').read_text()).group(1)}",
          "B", B55, "course_final/results/B_exp55/*", "per_window_denominators; .dat header", "windows; draws", SAVED_C)
    pc = pd.read_csv(cf / "V2_standalone/paired_cost.csv").set_index("scenario").mean_single_minus_dual
    claim("g4", "g", "Break-even sensing cost .4015p - .0100 (normalized units/episode)", ".4015p-.0100",
          f"{f(pc['Routine anomaly'] - pc['Nominal'], 4).lstrip('0')}p-{f(-pc['Nominal'], 4).lstrip('0')}", "C", C_COMMIT,
          "results/V2_standalone/paired_cost.csv", "C*(p) = p*saving_routine + (1-p)*saving_nominal",
          "normalized units/episode; 1,000 paired episodes", SAVED_C)
    j76 = json.loads((B / "results/multi-generator/76-fleet-ablation-summary.json").read_text())
    s76 = {s["defense"]: s for s in j76["summary"]}
    rep76 = {"uniform": "2,164/4,058", "D0": "2,072/3,491", "omnibus-risk": "1,431/2,271", "D1": "1,521/2,257",
             "D2": "1,517/2,262", "D3": "1,976/3,890"}
    for k, repv in rep76.items():
        claim(f"g5.{k}", "g", f"B76 {k}: mean / 95th pct exposure (100 audits)", repv,
              f"{f(s76[k]['unrecovered'])}/{f(s76[k]['p95'])}", "B", B59, "results/multi-generator/76-fleet-ablation-summary.json",
              f"summary[defense={k}]", "$/episode; 100 paired seeds, budget 100", SAVED_B)
    c76 = next(c for c in j76["contrasts"] if c["id"] == s76["omnibus-risk"]["id"])["unrecovered"]
    claim("g6", "g", "Continuous omnibus vs uniform paired improvement", "732 [559, 905]",
          f"{f(-c76[0])} [{f(-c76[2])}, {f(-c76[1])}]", "B", B59, "76-fleet-ablation-summary.json",
          "contrasts[omnibus-risk vs uniform].unrecovered (mean, lo, hi)", "$/episode", SAVED_B)
    claim("g7", "g", "Continuous omnibus has the lowest mean; learned (D2) not below it", "yes",
          "yes" if min(s76, key=lambda k: s76[k]["unrecovered"]) == "omnibus-risk" else "no", "B", B59,
          "76-fleet-ablation-summary.json", "argmin unrecovered", "-", SAVED_B)
    j75 = json.loads((B / "results/multi-generator/75-fleet-feasibility-summary.json").read_text())
    s75 = {(s["defense"], s["budget"], s["fine"]): s for s in j75["summary"]}
    okc = (s75[("D3", 100, 1200)]["certificate"] == 1 and s75[("D3", 100, 1200)]["unrecovered"] > s75[("D2", 100, 1200)]["unrecovered"]
           and s75[("D3", 50, 1200)]["certificate"] == 0)
    claim("g8", "g", "B75: D3 certifies at 100 audits (fine $1,200) yet has higher exposure than D2; fails at 50", "yes",
          "yes" if okc else "no", "B", B59, "results/multi-generator/75-fleet-feasibility-summary.json",
          "certificate and unrecovered at fine 1200", "-", SAVED_B,
          note=f"D3 {s75[('D3', 100, 1200)]['unrecovered']:.0f} vs D2 {s75[('D2', 100, 1200)]['unrecovered']:.0f}")
    j74 = json.loads((B / "results/multi-generator/74-fleet-resilience-summary.json").read_text())
    s74 = {(s["scenario"], s["defense"]): s for s in j74["summary"]}
    c74 = {c["id"]: c["unrecovered"] for c in j74["contrasts"]}
    claim("g9", "g", "B74: 24 configurations, 100 paired seeds, 50 windows, every arm spends 50 audits", "24/100/50/50",
          f"{len(j74['summary'])}/{j74['runs']}/{max(s['horizon'] for s in j74['summary'])}/"
          f"{'50' if all(abs(s['audits'] - 50) < 1e-9 for s in j74['summary']) else 'varies'}", "B", B59,
          "results/multi-generator/74-fleet-resilience-summary.json", "summary length, runs, horizon, audits", "-", SAVED_B)
    t74 = {"nominal": "0/0/0/0; 0/0", "stationary": "32.08/26.67/26.28/34.00; 37.30/30.75",
           "shift": "39.91/36.51/36.56/41.55; 43.27/40.16", "noise": "32.03/28.38/27.76/34.00; 36.96/34.58",
           "rare": "36.12/31.08/30.69/38.24; 41.02/35.51", "holdout": "13.85/9.56/9.55/15.94; 19.96/14.35"}
    for sc, repv in t74.items():
        nd = 0 if sc == "nominal" else 2
        v = "/".join(f(s74[(sc, d)]["unrecovered"] / 1000, nd) for d in ("D0", "D1", "D2", "D3")) + "; " + \
            "/".join(f(s74[(sc, d)]["p95"] / 1000, nd) for d in ("D0", "D2"))
        claim(f"g10.{sc}", "g", f"Table B74 {sc}: mean D0-D3; p95 D0, D2", repv, v, "B", B59,
              "74-fleet-resilience-summary.json", "summary.unrecovered, summary.p95", "k$/episode; 100 paired seeds", SAVED_B)
    claim("g11", "g", "B74 nominal per-owner false-alarm rates D0-D3", "0.462/0.396/0.416/0.458",
          "/".join(f(100 * s74[("nominal", d)]["falseAlarm"], 3) for d in ("D0", "D1", "D2", "D3")), "B", B59,
          "74-fleet-resilience-summary.json", "summary[nominal].falseAlarm", "% of honest owner-windows", SAVED_B)
    st0, st2 = s74[("stationary", "D0")], s74[("stationary", "D2")]
    cst = c74[st2["id"]]
    claim("g12", "g", "B74 stationary: D2 reduces mean 18.1%, paired saving $5,804 [5,085, 6,523], p95 -17.6%",
          "18.1/5,804 [5,085, 6,523]/17.6",
          f"{f(100 * (1 - st2['unrecovered'] / st0['unrecovered']), 1)}/{f(-cst[0])} [{f(-cst[2])}, {f(-cst[1])}]/"
          f"{f(100 * (1 - st2['p95'] / st0['p95']), 1)}", "B", B59, "74-fleet-resilience-summary.json",
          "summary, contrasts (D2 vs D0 stationary)", "$/episode; 100 paired seeds", SAVED_B)
    sd0 = (st0["interval"][2] - st0["unrecovered"]) * np.sqrt(j74["runs"]) / 1.96
    sd2 = (st2["interval"][2] - st2["unrecovered"]) * np.sqrt(j74["runs"]) / 1.96
    claim("g13", "g", "Stationary episode SDs recovered from normal MC intervals (D0, D2)", "3,192/2,648",
          f"{f(sd0)}/{f(sd2)}", "B", B59, "74-fleet-resilience-summary.json",
          "sd=(hi-mean)*sqrt(n)/1.96, interval from fleet.interval()", "$/episode", SAVED_B)
    claim("g14", "g", "B74 noise misspecification honest alarm frequency D0 / D2", "19.0/14.0",
          f"{f(100 * s74[('noise', 'D0')]['falseAlarm'], 1)}/{f(100 * s74[('noise', 'D2')]['falseAlarm'], 1)}",
          "B", B59, "74-fleet-resilience-summary.json", "summary[noise].falseAlarm", "% of honest owner-windows", SAVED_B)
    con = ("stationary", "shift", "noise", "rare", "holdout")
    okd = all(s74[(c, d)]["unrecovered"] < s74[(c, "D0")]["unrecovered"] for c in con for d in ("D1", "D2"))
    okd3 = all(s74[(c, "D3")]["unrecovered"] > s74[(c, "D0")]["unrecovered"] for c in con)
    okd1 = s74[("shift", "D1")]["unrecovered"] < s74[("shift", "D2")]["unrecovered"]
    okp = all(c74[s74[(c, 'D2')]['id']][2] < 0 for c in con)
    claim("g15", "g", "D1,D2 < D0 in all contested conditions; D1 < D2 under shift; D3 > D0; all D2-D0 intervals < 0",
          "yes/yes/yes/yes", "/".join("yes" if x else "no" for x in (okd, okd1, okd3, okp)), "B", B59,
          "74-fleet-resilience-summary.json", "summary.unrecovered; contrasts", "-", SAVED_B)
    claim("g16", "g", "B74 stationary unused feasible export D0 -> D2", "41.51->36.86",
          f"{f(st0['unused'], 2)}->{f(st2['unused'], 2)}", "B", B59, "74-fleet-resilience-summary.json",
          "summary[stationary].unused", "MWh/episode", SAVED_B)
    j78 = json.loads((B / "results/multi-generator/78-fleet-tradeoff-summary.json").read_text())
    s78 = {(s["defense"], s["scenario"], s["budget"]): s for s in j78["summary"]}
    n2, c2 = s78[("D2", "nominal", 50)], s78[("D2", "stationary", 50)]
    no, co = s78[("optional-economic", "nominal", 50)], s78[("optional-economic", "stationary", 50)]
    claim("g17", "g", "B78 (50 paired seeds, cap 50): audits nominal D2/opt, contested D2/opt", "50/50/35.16/44.12",
          f"{j78['runs']}/{f(n2['audits'])}/{f(no['audits'], 2)}/{f(co['audits'], 2)}", "B", B59,
          "results/multi-generator/78-fleet-tradeoff-summary.json", "arms 32/44 (nominal), 33/45 (stationary)", "audits/episode", SAVED_B,
          note=f"D2 stationary audits {c2['audits']}")
    claim("g18", "g", "B78 contested exposure D2/opt and p95 D2/opt", "26,645/29,965; 31,959/36,230",
          f"{f(c2['unrecovered'])}/{f(co['unrecovered'])}; {f(c2['p95'])}/{f(co['p95'])}", "B", B59,
          "78-fleet-tradeoff-summary.json", "arms 33/45", "$/episode", SAVED_B)
    gap = co["unrecovered"] - c2["unrecovered"]; sn = n2["audits"] - no["audits"]; sc_ = c2["audits"] - co["audits"]
    thr = .1 * gap / (.9 * sn + .1 * sc_)
    claim("g19", "g", "Cost difference coefficients 3,320.29p - c_A[14.84(1-p) + 5.88p]; break-even at p=.1", "3,320.29/14.84/5.88/23.81",
          f"{f(gap, 2)}/{f(sn, 2)}/{f(sc_, 2)}/{f(thr, 2)}", "B", B59, "78-fleet-tradeoff-summary.json",
          "gap=L_opt-L_D2; savings=50-audits; c*=p*gap/((1-p)*s_nom+p*s_con)", "$/episode; $/audit", SAVED_B)
    ss = pd.read_csv(cf / "V2_standalone/stress_summary.csv")
    sd_ = ss[ss.scenario == "Stochastic disturbance"].set_index("design")
    claim("g20", "g", "Stochastic disturbance (1,000 paired episodes): mean cost single->dual; p95 loss", "1000/4.04->3.70/6/6",
          f"{int(sd_.runs['Dual'])}/{f(sd_.mean_cost['Single'], 2)}->{f(sd_.mean_cost['Dual'], 2)}/{f(sd_.p95_loss['Single'])}/{f(sd_.p95_loss['Dual'])}",
          "C", C_COMMIT, "results/V2_standalone/stress_summary.csv", "scenario=Stochastic disturbance", "normalized units", SAVED_C)

    # ------------------------------------------------------------------ section h / Scope answers
    pyt = (a.logs / "A_pytest.log").read_text()
    m = re.search(r"(\d+) passed", pyt); fail = re.search(r"(\d+) failed", pyt)
    claim("h1", "h", "Repository A tests pass", "23/23", f"{m.group(1)}/{int(m.group(1)) + (int(fail.group(1)) if fail else 0)}",
          "A", A_PIN, "tests/ (pytest)", "pytest summary line", "tests", "rerun in this gate",
          command="cd A && PYTHONPATH=code python -m pytest -q")
    st = (a.logs / "A_git_status_after_rerun.txt").read_text().splitlines()
    changed = [l for l in st if l.strip() and not l.startswith("##")]
    claim("h2", "h", "18 committed A result files reproduced byte-for-byte", "18 identical",
          f"{18 - len(changed)} identical", "A", A_PIN, "results/** (18 tracked files)",
          "git status after rerunning the 5 documented scripts", "files", "rerun in this gate",
          command="for s in coordination_information opponent_learning strategic_violations violation_summary monitor_records; do python code/scripts/$s.py; done; git status --short")
    d = fl.operating_margin["D_P_EQ_FULL"] - fl.operating_margin["RULE_A"]
    claim("h3", "h", "Scope Q1: +$6,241/day, 50/60 days, 63% less attempted overflow than the rule", "6,241/50/63",
          f"{f(d.mean())}/{int((d > 1e-6).sum())}/{f(100 * (1 - ov['D_P_EQ_FULL'].mean() / ov['RULE_A'].mean()))}",
          "C", C_COMMIT, "results/A_rule_benchmark/highs/*.csv", "as d6-d9", "$/day; days; %", SAVED_C)
    claim("h4", "h", "Scope Q2: +$1,343/day over zero-rival; central +$593/day", "1,343/593", f"{f(gainfull)}/{f(cen)}",
          "C", C_COMMIT, "results/A_rule_benchmark/highs/owner_day.csv", "as d10-d11", "$/day", SAVED_C)

    # rerun-reproduction statements in section h (gate reruns vs saved outputs)
    ev = a.evidence or Path(a.out).parent / "evidence"
    rc = list(csv.DictReader(open(ev / "reruns_vs_saved.csv")))
    bench = [r for r in rc if r["item"].startswith("A_rule_benchmark/") or r["item"].startswith("benchmark_checks")]
    ok_b = [r for r in bench if r["status"] in ("equal", "byte-identical") and float(r["max_abs_diff"]) == 0]
    claim("h5", "h", "60-day matched benchmark (HiGHS and Gurobi) reproduces saved values exactly", "exact",
          "exact" if bench and len(ok_b) == len(bench) else f"{len(ok_b)}/{len(bench)} exact",
          "C", C_COMMIT, "evidence/reruns_vs_saved.csv", f"{len(bench)} benchmark files/fields, max |diff| 0",
          "all saved values (wall-time column excluded)", "rerun in this gate",
          command="python -I scripts/compare_reruns.py (see logs/compare_reruns.log)")
    bc = list(csv.DictReader(open(ev / "b_reruns_vs_saved.csv")))
    grp = {"39/41/45": [r for r in bc if "historical" in r["item"]],
           "64--66": [r for r in bc if "multi-" in r["item"]],
           "55": [r for r in bc if r["item"].startswith("B 55-") or r["item"].startswith("B analysis")],
           "71--78": [r for r in bc if "fleet" in r["item"]]}
    for cid, (lab, rs) in zip(("h6", "h7", "h7b", "h8"), grp.items()):
        good = [r for r in rs if r["status"] != "DIFFERENT"]
        claim(cid, "h", f"B experiments {lab} reproduce their saved values exactly", "exact",
              "exact" if rs and len(good) == len(rs) else f"{len(good)}/{len(rs)}",
              "B", {"39/41/45": B_HIST, "55": B55}.get(lab, B59), "evidence/b_reruns_vs_saved.csv",
              "; ".join(f"{r['item'].split()[-1]}: {r['status']}" for r in rs), "files", "rerun in this gate",
              command="python -I scripts/compare_b_reruns.py (see logs/compare_b_reruns.log)",
              note={"64--66": "64-66 committed .dat write integers without '.0'; values compared numerically",
                    "55": "rerun from the prototype archive; .dat header line records numpy 2.5.4 vs saved 2.5.5"}.get(lab, ""))
    ut = (a.logs / "B59_unittest.log").read_text()
    ran = re.search(r"Ran (\d+) tests", ut); errs = re.search(r"errors=(\d+)", ut); fails = re.search(r"failures=(\d+)", ut)
    err_lines = [l for l in ut.splitlines() if l.startswith(("ERROR:", "FAIL:"))]
    plot_only = all("test_plotting_backends" in l for l in err_lines)
    claim("h9", "h", "B regression suite passes except three plotting tests", "3 plotting errors",
          f"{(int(errs.group(1)) if errs else 0) + (int(fails.group(1)) if fails else 0)} "
          f"{'plotting' if plot_only else 'NON-plotting'} errors",
          "B", B59, "tests/ (unittest)", f"Ran {ran.group(1) if ran else '?'} tests; ERROR lines: {len(err_lines)}",
          "tests", "rerun in this gate", command="cd B && python -m unittest discover -s tests -v",
          note="make plot step: 'Expected one dataset for 56-canonical-directional-weights; found 0' (dataset not in a clean checkout)")

    # ------------------------------------------------------------------ figure source
    fig = pd.read_csv(a.fig_csv or Path(a.out).parent / "report/fleet74_paired.csv")
    okf = True
    for _, row in fig.iterrows():
        sc = {"Stationary learner": "stationary", "Mid-episode shift": "shift", "Noisier reference": "noise",
              "Rare high-impact": "rare", "Alternative learner": "holdout"}[row.scenario]
        c = c74[s74[(sc, "D2")]["id"]]
        okf &= abs(row.delta_d2_minus_d0 - c[0]) < 1e-9 and abs(row.delta_lo - c[1]) < 1e-9 and abs(row.delta_hi - c[2]) < 1e-9
    claim("fig1", "g", "Figure (D2 vs D0 paired reductions) data equal B74 JSON contrasts", "yes", "yes" if okf else "no",
          "B", B59, "74-fleet-resilience-summary.json -> report/fleet74_paired.csv", "contrasts for arms 6,10,14,18,22",
          "$/episode", SAVED_B, command="python report/make_figure.py --b-root <B@59fbe09>")

    with open(a.out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(ROWS[0].keys()))
        w.writeheader(); w.writerows(ROWS)
    bad = [x for x in ROWS if x["result"] != "pass"]
    print(f"{len(ROWS)} claim rows; {len(ROWS) - len(bad)} pass; {len(bad)} mismatch")
    for x in bad:
        print("MISMATCH", x["claim_id"], "| reported:", x["reported_value"], "| verified:", x["verified_value"])
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
