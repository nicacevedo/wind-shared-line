"""Report figures from saved course_final/results CSV/JSON files (no simulation).

Usage:  python make_figures.py            (from any directory)
Needs:  numpy, matplotlib (scripts/v2_standalone/requirements.txt).
Writes: fig1_dispatch_benchmark.{pdf,png}, fig2_learning.{pdf,png},
        fig3_monitoring_design.{pdf,png} and the plotted values as fig*_data.csv.
"""
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
RES = HERE.parent / "results"
BLUE, ORANGE, GRAY = "#257de0", "#f47230", "#666666"
plt.rcParams.update({"font.size": 8, "axes.titlesize": 8, "axes.labelsize": 8,
                     "legend.fontsize": 7, "xtick.labelsize": 7, "ytick.labelsize": 7,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "savefig.dpi": 300, "pdf.fonttype": 42})


def rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def interval(s):
    lo, hi = s.strip("[]").split(",")
    return float(lo), float(hi)


def save(fig, name, data, header):
    fig.savefig(HERE / f"{name}.pdf", bbox_inches="tight", metadata={"CreationDate": None})
    fig.savefig(HERE / f"{name}.png", bbox_inches="tight")
    with open(HERE / f"{name}_data.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(header); w.writerows(data)
    plt.close(fig)


# ---------------------------------------------------------------- Figure 1 (RQ1)
def fig1():
    comp = rows(RES / "A_rule_benchmark/analysis/matched_policy_comparison.csv")
    order = [("D_P_EQ_NONE", "Optimizing, zero-\nrival forecast"),
             ("D_P_EQ_FULL", "$\\varepsilon$-Nash, rival\nplans known"),
             ("C_P", "Central planner\n(benchmark)")]
    subsets = [("all 60 days", "All 60 days", BLUE, "o"),
               ("30 held-out days (thresholds not calibrated on them)", "30 held-out days", ORANGE, "s")]
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.0, 2.3), gridspec_kw={"width_ratios": [1.35, 1]})
    data = []
    for j, (sub, lab, col, mk) in enumerate(subsets):
        for i, (pol, _) in enumerate(order):
            r = next(x for x in comp if x["subset"] == sub and x["policy"] == pol)
            m = float(r["margin_minus_RULE_A_mean"]); lo, hi = interval(r["margin_minus_RULE_A_boot95"])
            y = i + (j - .5) * .25
            a.errorbar(m / 1e3, y, xerr=[[(m - lo) / 1e3], [(hi - m) / 1e3]], fmt=mk, color=col,
                       ms=4, capsize=2, lw=1, label=lab if i == 0 else None)
            data.append(["fig1a", sub, pol, m, lo, hi])
    a.axvline(0, color=GRAY, lw=.6)
    a.set_yticks(range(3)); a.set_yticklabels([o[1] for o in order]); a.invert_yaxis()
    a.set_xlabel("Fleet operating margin minus fixed rule (k\\$/day)\nmean, paired 95% bootstrap CI over days")
    a.legend(frameon=False, loc="lower right")
    a.set_title("(a) Paired margin gain over the fixed rule", loc="left")
    pols = [("RULE_A", "Rule"), ("D_P_EQ_NONE", "Zero-\nrival"),
            ("D_P_EQ_FULL", "$\\varepsilon$-Nash"), ("C_P", "Central")]
    vals = [float(next(x for x in comp if x["subset"] == "all 60 days" and x["policy"] == p)
                  ["attempted_overflow_mean"]) for p, _ in pols]
    b.bar(range(4), vals, color=BLUE, width=.6)
    for i, v in enumerate(vals):
        b.text(i, v + 8, f"{v:.0f}", ha="center", va="bottom", fontsize=7)
        data.append(["fig1b", "all 60 days", pols[i][0], v, "", ""])
    b.set_xticks(range(4)); b.set_xticklabels([p[1] for p in pols])
    b.set_ylabel("Attempted overflow (MWh/day)"); b.set_ylim(0, max(vals) * 1.18)
    b.set_title("(b) Attempted overflow above K = 156.95 MW", loc="left")
    fig.tight_layout(w_pad=3)
    save(fig, "fig1_dispatch_benchmark", data, ["panel", "subset", "policy", "value", "ci_lo", "ci_hi"])


# ---------------------------------------------------------------- Figure 2 (RQ2)
def fig2():
    q = rows(RES / "A_learning/belief_by_hour_quantiles.csv")
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.0, 2.3), gridspec_kw={"width_ratios": [1.2, 1]})
    data = []
    for regime, lab, col in [("fixed", "Rival policy fixed (control)", BLUE),
                             ("switch", "Rival switches policy at hour 12", ORANGE)]:
        rr = sorted((x for x in q if x["regime"] == regime), key=lambda x: int(x["hour"]))
        h = np.array([int(x["hour"]) + 1 for x in rr])  # posterior after observing hour index
        med = np.array([float(x["50%"]) for x in rr])
        lo = np.array([float(x["25%"]) for x in rr]); hi = np.array([float(x["75%"]) for x in rr])
        a.plot(h, lo, color=col, lw=.6, alpha=.7); a.plot(h, hi, color=col, lw=.6, alpha=.7)
        a.plot(h, med, color=col, lw=1.5, label=lab)
        data += [["fig2a", regime, int(hh), m, l, u] for hh, m, l, u in zip(h, med, lo, hi)]
    a.axhline(.75, color=GRAY, lw=.8, ls="--"); a.text(1.5, .685, "recognition threshold 0.75", fontsize=6.5, color=GRAY)
    a.axvline(12, color=GRAY, lw=.6)
    a.set_xlim(1, 24); a.set_xticks([1, 6, 12, 18, 24])
    a.set_xlabel("Hour of day (belief after that hour's observation)")
    a.set_ylabel("Belief in alternative rival policy")
    a.legend(frameon=False, loc="upper left"); a.set_ylim(0, 1.08)
    a.set_title("(a) Focal belief: median (thick), IQR (thin)", loc="left")

    d = sorted((x for x in rows(RES / "A_learning/paired_daily_recomputed.csv") if x["reference"] == "frozen"),
               key=lambda x: x["day"])
    s = next(x for x in rows(RES / "A_learning/paired_summary_recomputed.csv")
             if x["reference"] == "frozen" and x["metric"] == "focal_net")
    v = np.array([float(x["focal_net"]) for x in d])
    v[np.abs(v) < 1e-6] = 0.0
    b.axhline(0, color=GRAY, lw=.6)
    b.plot(range(1, 21), v, "o", color=BLUE, ms=3.5, label="Day (update minus frozen 50/50)")
    m, lo, hi = float(s["mean"]), float(s["boot_lo"]), float(s["boot_hi"])
    b.errorbar(22.5, m, yerr=[[m - lo], [hi - m]], fmt="D", color=ORANGE, ms=4, capsize=2, lw=1,
               label=f"Mean {m:+.2f} \\$/day, 95% CI [{lo:.1f}, {hi:.1f}]")
    b.set_xticks([1, 5, 10, 15, 20]); b.set_xlim(0, 24)
    b.set_xlabel("Evaluation day (11-30 April 2025)"); b.set_ylabel("Focal net settlement change (\\$/day)")
    b.legend(frameon=False, loc="lower left")
    b.set_title(f"(b) Updating vs frozen beliefs: {int((v == 0).sum())}/20 days identical", loc="left")
    data += [["fig2b", "adaptive", i + 1, x, "", ""] for i, x in enumerate(v)]
    data.append(["fig2b_mean", "adaptive", "", m, lo, hi])
    fig.tight_layout(w_pad=3)
    save(fig, "fig2_learning", data, ["panel", "regime", "x", "value", "lo", "hi"])


# ---------------------------------------------------------------- Figure 3 (RQ3, g)
def fig3():
    an = json.load(open(RES / "B_exp55/analysis_default_H168_T4.json"))
    designs = [("aggregate", "Aggregate\n(original)"), ("agg+end SOC", "+ end\nSOC"),
               ("agg+full SOC", "+ full\nSOC path"), ("components", "Component\nmeters")]
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.0, 2.4), gridspec_kw={"width_ratios": [1, 1.15]})
    x = np.arange(4); w = .36; data = []
    honest = [an["per_week"][k]["null_mc"]["mean"] for k, _ in designs]
    honest_se = [an["per_week"][k]["null_mc"]["se"] for k, _ in designs]
    disc = [an["per_week"][k]["power"]["mean"] for k, _ in designs]
    disc_se = [an["per_week"][k]["power"]["se"] for k, _ in designs]
    a.bar(x - w / 2, np.array(honest) * 100, w, yerr=np.array(honest_se) * 196, color=GRAY, alpha=.55,
          label="Honest report (false alarm)", capsize=1.5, error_kw={"lw": .8})
    a.bar(x + w / 2, np.array(disc) * 100, w, yerr=np.array(disc_se) * 196, color=BLUE,
          label="Discrepant report (alarm)", capsize=1.5, error_kw={"lw": .8})
    for i, (k, _) in enumerate(designs):
        data.append(["fig3a", k, honest[i], honest_se[i], disc[i], disc_se[i]])
    a.axhline(5, color=GRAY, lw=.6, ls="--")
    a.set_xticks(x); a.set_xticklabels([d[1] for d in designs])
    a.set_ylabel("Alarm rate per 4-h window (%)"); a.set_ylim(0, 26)
    a.legend(frameon=False, loc="upper left")
    a.set_title("(a) Same trajectories, four observation designs", loc="left")

    pc = rows(RES / "V2_standalone/paired_cost.csv")
    lab = [r["scenario"] for r in pc]; m = np.array([float(r["mean_single_minus_dual"]) for r in pc])
    se = np.array([float(r["se"]) for r in pc]); y = np.arange(len(pc))
    b.errorbar(m, y, xerr=1.96 * se, fmt="o", color=BLUE, ms=3.5, capsize=2, lw=1)
    b.axvline(0, color=GRAY, lw=.6)
    b.set_yticks(y); b.set_yticklabels(lab); b.invert_yaxis()
    b.set_xlabel("Cost saving of dual over single diagnostic\n(normalized units/episode, mean \u00b1 1.96 paired SE)")
    b.set_title("(b) Synthetic stress test, 1,000 paired episodes each", loc="left")
    data += [["fig3b", r, mm, s, "", ""] for r, mm, s in zip(lab, m, se)]
    fig.tight_layout(w_pad=2)
    save(fig, "fig3_monitoring_design", data, ["panel", "item", "v1", "v2", "v3", "v4"])


if __name__ == "__main__":
    fig1(); fig2(); fig3()
    print("wrote", sorted(p.name for p in HERE.glob("fig*")))
