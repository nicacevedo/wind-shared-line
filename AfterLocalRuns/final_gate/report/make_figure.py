"""Regenerate the report's only figure (fleet_paired.pdf) directly from repository B's
checked-in experiment-74 summary, and re-check the derived numbers quoted in section g.

Source: repository B (subhamsaha1997/wargame) commit 59fbe095119364b793e1398a83d5b1603a4d66af
  results/multi-generator/74-fleet-resilience-summary.json  (100 paired seeds per arm)
  results/multi-generator/78-fleet-tradeoff-summary.json    (50 paired seeds per arm)
The fleet results are unchanged at B origin/main ca17bcf (only manuscript files changed).

Usage (NumPy, Matplotlib):
  python make_figure.py --b-root /path/to/wargame-at-59fbe09
Writes fleet_paired.pdf and fleet74_paired.csv (an extracted table, not episode data)
next to this script. Exits non-zero if any check fails. Aggregates only; no simulation.
"""
import argparse
import csv
import json
from math import ceil, sqrt
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
LABELS = [("stationary", "Stationary learner"), ("shift", "Mid-episode shift"), ("noise", "Noisier reference"),
          ("rare", "Rare high-impact"), ("holdout", "Alternative learner")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--b-root", type=Path, required=True, help="checkout of repository B at 59fbe09")
    ap.add_argument("--out-dir", type=Path, default=HERE, help="where to write fleet_paired.pdf and fleet74_paired.csv")
    a = ap.parse_args()
    a.out_dir.mkdir(parents=True, exist_ok=True)
    res = a.b_root / "results/multi-generator"
    j74 = json.loads((res / "74-fleet-resilience-summary.json").read_text())
    j78 = json.loads((res / "78-fleet-tradeoff-summary.json").read_text())
    assert j74["runs"] == 100 and j78["runs"] == 50
    s74 = {(s["scenario"], s["defense"]): s for s in j74["summary"]}
    c74 = {c["id"]: c for c in j74["contrasts"]}

    rows = []
    for sc, label in LABELS:
        d0, d2 = s74[(sc, "D0")], s74[(sc, "D2")]
        c = c74[d2["id"]]
        assert c["reference"] == d0["id"], "contrast must be D2 minus D0 in the same scenario"
        mean, lo, hi = c["unrecovered"]
        assert abs(d2["unrecovered"] - d0["unrecovered"] - mean) < 1e-7  # paired mean = difference of means
        assert lo <= mean <= hi < 0 and d2["p95"] < d0["p95"]
        rows.append(dict(scenario=label, d0_mean=d0["unrecovered"], d2_mean=d2["unrecovered"],
                         d0_lo=d0["interval"][1], d0_hi=d0["interval"][2], d2_lo=d2["interval"][1],
                         d2_hi=d2["interval"][2], d0_p95=d0["p95"], d2_p95=d2["p95"],
                         delta_d2_minus_d0=mean, delta_lo=lo, delta_hi=hi, runs=j74["runs"]))
    with (a.out_dir / "fleet74_paired.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)

    v = -np.array([r["delta_d2_minus_d0"] for r in rows]) / 1000
    lo = -np.array([r["delta_hi"] for r in rows]) / 1000
    hi = -np.array([r["delta_lo"] for r in rows]) / 1000
    plt.rcParams.update({"font.size": 9, "axes.labelsize": 9, "axes.spines.top": False,
                         "axes.spines.right": False, "pdf.fonttype": 42})
    fig, ax = plt.subplots(figsize=(7.0, 2.0)); y = np.arange(len(rows))
    ax.errorbar(v, y, xerr=[v - lo, hi - v], fmt="o", color="#176B75", capsize=3)
    ax.axvline(0, color="#999999", lw=.8); ax.set_xlim(0, 7)
    ax.set_yticks(y, [r["scenario"] for r in rows]); ax.invert_yaxis()
    ax.set_xlabel("Reduction in modeled unrecovered gain (thousand $/episode)"); ax.grid(axis="x", alpha=.2)
    fig.tight_layout(pad=.6); fig.savefig(a.out_dir / "fleet_paired.pdf"); plt.close(fig)

    # Derived numbers quoted in section g (stationary row): relative reductions and episode SDs.
    r0 = rows[0]; n = j74["runs"]
    sd0 = (r0["d0_hi"] - r0["d0_mean"]) * sqrt(n) / 1.96
    sd2 = (r0["d2_hi"] - r0["d2_mean"]) * sqrt(n) / 1.96
    assert round(100 * (1 - r0["d2_mean"] / r0["d0_mean"]), 1) == 18.1
    assert round(100 * (1 - r0["d2_p95"] / r0["d0_p95"]), 1) == 17.6
    assert round(sd0) == 3192 and round(sd2) == 2648
    # p95 is the empirical order statistic ceil(.95 n) used by fleet.py.
    assert ceil(.95 * n) == 95

    # B78 (50 paired seeds, cap 50): forced D2 vs optional economic priority.
    s78 = {(s["defense"], s["scenario"], s["budget"]): s for s in j78["summary"]}
    n2, c2 = s78[("D2", "nominal", 50)], s78[("D2", "stationary", 50)]
    no, co = s78[("optional-economic", "nominal", 50)], s78[("optional-economic", "stationary", 50)]
    gap = co["unrecovered"] - c2["unrecovered"]
    s_nom, s_con = n2["audits"] - no["audits"], c2["audits"] - co["audits"]
    thr = .1 * gap / (.9 * s_nom + .1 * s_con)
    assert round(gap, 2) == 3320.29 and round(s_nom, 2) == 14.84 and round(s_con, 2) == 5.88
    assert round(thr, 2) == 23.81
    print(f"OK: figure regenerated from B74 JSON; stationary SDs {sd0:.2f}, {sd2:.2f}; "
          f"B78 gap {gap:.2f}, audit savings {s_nom:.2f}/{s_con:.2f}, break-even ${thr:.4f}/audit at p=.1")


if __name__ == "__main__":
    main()
