"""Print a one-day demonstration trace from saved repository A records (no solver).

Usage:  python demo_trace.py [--day 2025-04-15] [--regime switch]

Part 1: hourly epsilon-Nash dispatch of the five owners on one day (compliant case of
        A's strategic_violations study): price, fleet request vs. limit K, accepted export,
        attempted overflow and fleet SOC.
Part 2: the focal owner's (WIND2) belief path on the same day in the chosen learning regime
        (fixed rival, switch at hour 12, or adaptive), with request/accepted export, from
        which the learner infers the rival aggregate (exact if cut back, bound otherwise).
Units: MW for one-hour intervals (= MWh), $/MWh, belief in [0, 1].
"""
import argparse
import csv
from collections import defaultdict
from pathlib import Path

RES = Path(__file__).resolve().parent.parent / "results"
K = 156.95175


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--day", default="2025-04-15")
    ap.add_argument("--regime", default="switch", choices=["fixed", "switch", "adaptive"])
    a = ap.parse_args()

    agg = defaultdict(lambda: defaultdict(float))
    with open(RES / "A_violations/hourly.csv", newline="") as f:
        for r in csv.DictReader(f):
            if r["case"] == "compliant" and r["day"].startswith(a.day):
                h = int(r["hour"]); g = agg[h]
                g["price"] = float(r["price"])
                for k in ("wind", "request", "export", "soc", "margin"):
                    g[k] += float(r[k])
    if not agg:
        raise SystemExit(f"day {a.day} not in 2025-04-11..2025-04-30")
    print(f"Part 1. epsilon-Nash dispatch, 5 owners, {a.day} (K = {K:.2f} MW)")
    print(f"{'hour':>4} {'price':>8} {'wind':>8} {'request':>8} {'accepted':>8} {'overflow':>8} {'fleetSOC':>8}")
    tot = 0.0
    for h in sorted(agg):
        g = agg[h]; over = max(0.0, g["request"] - K); tot += g["margin"]
        print(f"{h:>4} {g['price']:>8.2f} {g['wind']:>8.2f} {g['request']:>8.2f} {g['export']:>8.2f} {over:>8.2f} {g['soc']:>8.2f}")
    print(f"fleet operating margin: ${tot:,.2f}")

    print(f"\nPart 2. focal owner WIND2 belief path, regime '{a.regime}', updating arm")
    print(f"{'hour':>4} {'request':>8} {'accepted':>8} {'obs':>6} {'prior':>7} {'posterior':>9}")
    with open(RES / "A_learning/committed_matched_beliefs/hourly.csv", newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["day"] == a.day and r["farm"] == "2"
                and r["regime"] == a.regime and r["method"] == "update"]
    for r in sorted(rows, key=lambda r: int(r["hour"])):
        q, x = float(r["request"]), float(r["accepted"])
        obs = "none" if q <= 1e-8 else ("exact" if q - x > 1e-8 else "bound")
        print(f"{int(r['hour']):>4} {q:>8.2f} {x:>8.2f} {obs:>6} {float(r['prior']):>7.3f} {float(r['posterior']):>9.3f}")


if __name__ == "__main__":
    main()
