"""Matched historical-input policy benchmark for Scope Q1-Q2 (Repo A, pinned commit).

Four policies are evaluated on the SAME complete operating days, initial SOC
(50% of energy capacity), terminal-SOC requirement, physical realization
(`realize_hour`) and settlement:

  C_P          centralized planner, perfect foresight (benchmark, not a Nash player)
  D_P_EQ_FULL  five owners, hourly epsilon-Nash of the remaining-horizon planning
               game (equal fee split, aggregate rival plan available)
  D_P_EQ_NONE  five owners optimizing with a zero-rival-export forecast (heuristic
               forecast, still optimizing)
  RULE_A       existing repository price-threshold storage rule for every owner
               (`wargame.learning.opponent.rule` + `direct_action`): charge from wind
               at or below the 50th percentile price, discharge above the 75th,
               terminal-safe; thresholds fixed from the first 30 complete days,
               exactly as in `code/scripts/opponent_learning.py`.

Information differs by design and is reported, not hidden: the optimizing arms see
the day's own wind and prices (perfect foresight); RULE_A sees the current price,
own SOC, and own future wind only for terminal-SOC safety; it never sees rival plans.

The first three cells are solved by the unmodified repository solver
(`solve_cell`); the script adds per-owner outputs, convergence diagnostics and the
rule arm. Nothing in the upstream checkout is written.

Usage (from anywhere):
  python A_matched_benchmark.py --upstream /path/to/A@2c542f3 --out DIR [--workers 4] [--limit N]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

CELLS = ("C_P", "D_P_EQ_FULL", "D_P_EQ_NONE")
FEE_PER_MWH = 100.0  # config poi.lambda_plus; equal split among 5 owners


def _setup(upstream: Path):
    os.chdir(upstream)  # config and data paths in the repository are relative
    sys.path.insert(0, str(upstream / "code"))


def rule_day(episode, thresholds):
    """Run the existing price-threshold rule for all owners on one day."""
    from wargame.learning.opponent import direct_action, rule
    from wargame.solvers.realize import realize_hour

    agents = episode.agents
    P = np.array([a.battery.P for a in agents]); E = np.array([a.battery.E for a in agents])
    eta_c = agents[0].battery.eta_c; eta_d = agents[0].battery.eta_d
    deg = np.array([a.battery.c_deg for a in agents])
    N, T = episode.W.shape
    s = np.array([a.battery.soc0 for a in agents], dtype=float)
    s0 = s.copy()
    q_plan = np.zeros((N, T)); q = np.zeros((N, T)); d_real = np.zeros((N, T))
    c_plan = np.zeros((N, T)); d_plan = np.zeros((N, T)); r_plan = np.zeros((N, T))
    soc = np.zeros((N, T + 1)); soc[:, 0] = s
    for h in range(T):
        price = episode.pi_RT[h]
        command = np.full(N, float(rule(price, thresholds)))
        remaining = np.minimum(episode.W[:, h + 1:], P[:, None]).sum(axis=1)
        c, d, r = direct_action(episode.W[:, h], price, s, P, E, command, eta_c, eta_d, remaining)
        c_plan[:, h], d_plan[:, h], r_plan[:, h] = c, d, r
        q_plan[:, h] = episode.W[:, h] - c + d - r
        q[:, h], _, d_real[:, h], _, s, _ = realize_hour(episode.W[:, h], c, d, r, agents, s, episode.K)
        soc[:, h + 1] = s
    assert np.all(soc[:, -1] >= s0 - 1e-6), "terminal SOC violated"
    assert not np.any((c_plan > 1e-6) & (d_plan > 1e-6)), "simultaneous charge/discharge"
    assert np.all(q.sum(axis=0) <= episode.K + 1e-6), "realized POI overflow"
    vplus = np.maximum(q_plan.sum(axis=0) - episode.K, 0.0)
    margin = (episode.pi_RT[None, :] * q - deg[:, None] * d_real).sum(axis=1)
    fee = FEE_PER_MWH * vplus.sum() / N * np.ones(N)
    return dict(margin=margin, fee=fee, attempted=float(vplus.sum()),
                realized_overflow=float(max(q.sum(axis=0).max() - episode.K, 0.0)),
                throughput=float((c_plan + d_plan).sum()), terminal_gap=float((soc[:, -1] - s0).min()),
                converged=None, max_gain=None, game_converged_frac=None, max_sweeps=None)


def cell_day(episode, cell, cfg):
    from wargame.experiments.metrics import episode_metrics
    from wargame.solvers.design_matrix import solve_cell

    res = solve_cell(episode, cell, cfg)
    m = episode_metrics(episode, res, cell)
    margin = np.array(m["per_agent_profit"])
    fee = np.array(m["per_agent_penalty_plus"])
    sweeps = getattr(res, "sweeps_by_hour", None)
    return dict(margin=margin, fee=fee, attempted=m["attempted_overflow_mwh"],
                realized_overflow=m["realized_overflow_mwh"], throughput=m["throughput_mwh"],
                terminal_gap=float((res.soc[:, -1] - res.soc[:, 0]).min()),
                simultaneous=m["simultaneous_charge_discharge_hours"],
                converged=m["converged"], max_gain=m["max_gain"],
                game_converged_frac=m["game_converged_hours_frac"],
                max_sweeps=(max(sweeps) if sweeps else None))


def one_day(args):
    upstream, day, thresholds, solver = args
    _setup(Path(upstream))
    from wargame.experiments.io import load_config
    from wargame.model.env import build_episode

    cfg = load_config(Path("config/base.yaml"))
    if solver:  # in-memory override only; pinned config default is HiGHS via CVXPY
        cfg["solver"] = solver
    names = cfg["data"]["primary_agents"]
    ep = build_episode(day, names, cfg)
    rows = []
    t0 = time.time()
    outs = {cell: cell_day(ep, cell, cfg) for cell in CELLS}
    outs["RULE_A"] = rule_day(ep, np.asarray(thresholds))
    for policy, o in outs.items():
        for i, name in enumerate(names):
            rows.append(dict(day=str(day)[:10], policy=policy, owner=name,
                             operating_margin=float(o["margin"][i]), fee_share=float(o["fee"][i]),
                             net_settlement=float(o["margin"][i] - o["fee"][i])))
    diag = [dict(day=str(day)[:10], policy=p, attempted_overflow_mwh=o["attempted"],
                 realized_overflow_mwh=o["realized_overflow"], throughput_mwh=o["throughput"],
                 min_terminal_soc_gap_mwh=o["terminal_gap"], simultaneous_hours=o.get("simultaneous", 0),
                 converged=o["converged"], max_unilateral_gain_usd=o["max_gain"],
                 game_converged_hours_frac=o["game_converged_frac"], max_sweeps_in_hour=o["max_sweeps"],
                 seconds=time.time() - t0) for p, o in outs.items()]
    return rows, diag


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--upstream", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--limit", type=int, default=0, help="first N days only (smoke test)")
    ap.add_argument("--solver", default="", help="CVXPY solver override, e.g. GUROBI (default: pinned config -> HIGHS)")
    a = ap.parse_args()
    upstream = a.upstream.resolve(); out = a.out.resolve(); out.mkdir(parents=True, exist_ok=True)
    _setup(upstream)
    import pandas as pd
    from wargame.experiments.io import assess_complete_days, load_config
    from wargame.model.env import build_episode

    cfg = load_config(Path("config/base.yaml"))
    names = cfg["data"]["primary_agents"]
    dates, _ = assess_complete_days(cfg, names)
    episodes = [build_episode(d, names, cfg) for d in dates]
    # Identical threshold definition to code/scripts/opponent_learning.py (rule A).
    thresholds = np.quantile(np.concatenate([e.pi_RT for e in episodes[:30]]), [.5, .75])
    calib_days = [str(e.day)[:10] for e in episodes[:30]]
    sel = dates[: a.limit] if a.limit else dates
    jobs = [(str(upstream), d, thresholds.tolist(), a.solver) for d in sel]
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=a.workers) as pool:
        results = list(pool.map(one_day, jobs))
    owner = pd.DataFrame([r for rows, _ in results for r in rows])
    diag = pd.DataFrame([r for _, ds in results for r in ds])
    owner["threshold_calibration_day"] = owner.day.isin(calib_days)
    diag["threshold_calibration_day"] = diag.day.isin(calib_days)
    owner.to_csv(out / "owner_day.csv", index=False)
    diag.to_csv(out / "policy_day_diagnostics.csv", index=False)
    meta = dict(upstream_commit=os.popen(f"git -C {upstream} rev-parse HEAD").read().strip(),
                days=len(sel), cells=list(CELLS) + ["RULE_A"],
                rule_thresholds_usd_per_mwh=dict(charge_at_or_below=float(thresholds[0]),
                                                 discharge_above=float(thresholds[1])),
                threshold_calibration_days=calib_days, seconds=time.time() - t0,
                solver=(a.solver or "pinned default (cvxpy HIGHS)"),
                fee_usd_per_mwh_attempted_overflow=FEE_PER_MWH, fee_split="equal (1/5)")
    (out / "metadata.json").write_text(json.dumps(meta, indent=2))
    print(json.dumps({k: v for k, v in meta.items() if k != "threshold_calibration_days"}, indent=2))


if __name__ == "__main__":
    main()
