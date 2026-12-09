"""Finite-horizon learning figure for slides, regenerated from repository B's committed
experiment-72 summary (replaces the stale 74.8/42.5/26.4 labels in the teammate's figure).

Source: B commit 59fbe095119364b793e1398a83d5b1603a4d66af,
        results/multi-generator/72-fleet-learning-summary.json (100 cold-start episodes per arm,
        budget = horizon, i.e. one audit per window on average).
Usage:  python make_b72_learning_figure.py --b-root /path/to/wargame-at-59fbe09
Writes b72_learning.pdf, b72_learning.png and b72_learning_data.csv next to this script.
These are separate cold starts at 20, 50 and 100 windows, not one trajectory.
"""
import argparse
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
EXPECTED = {("belief", 20): 73.83, ("belief", 50): 41.72, ("belief", 100): 26.13,
            ("q", 20): 23.015, ("q", 50): 26.604, ("q", 100): 26.593,
            ("fixed", 20): 100.0, ("fixed", 50): 100.0, ("fixed", 100): 100.0}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--b-root", type=Path, required=True)
    a = ap.parse_args()
    j = json.loads((a.b_root / "results/multi-generator/72-fleet-learning-summary.json").read_text())
    s = {(x["policy"], x["horizon"]): x for x in j["summary"]}
    rows = []
    for (p, h), want in EXPECTED.items():
        got = 100 * s[(p, h)]["violation"]
        assert abs(got - want) < 1e-9, (p, h, got, want)
        assert s[(p, h)]["budget"] == h
        rows.append(dict(policy=p, horizon=h, violation_pct=got, episodes=j["runs"]))
    with (HERE / "b72_learning_data.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

    hs = (20, 50, 100); x = np.arange(len(hs)); wd = .26
    fig, ax = plt.subplots(figsize=(5.2, 2.8))
    for k, (p, lab, col) in enumerate((("belief", "Belief learner", "#0072B2"), ("q", "Action-value learner", "#E69F00"),
                                       ("fixed", "Fixed overstatement", "#777777"))):
        v = [100 * s[(p, h)]["violation"] for h in hs]
        b = ax.bar(x + (k - 1) * wd, v, wd, label=lab, color=col)
        ax.bar_label(b, labels=[f"{y:.1f}" for y in v], fontsize=7, padding=1)
    ax.set_xticks(x, [str(h) for h in hs]); ax.set_xlabel("Decision windows (separate cold starts)")
    ax.set_ylabel("Violation rate (%)"); ax.set_ylim(0, 135); ax.set_yticks(range(0, 101, 20))
    ax.spines[["top", "right"]].set_visible(False); ax.legend(fontsize=7, frameon=False, ncol=3, loc="upper center")
    fig.tight_layout()
    fig.savefig(HERE / "b72_learning.pdf"); fig.savefig(HERE / "b72_learning.png", dpi=200); plt.close(fig)
    print("OK: B72 figure regenerated; belief 73.83/41.72/26.13%, action-value 23.02/26.60/26.59%, fixed 100%")


if __name__ == "__main__":
    main()
