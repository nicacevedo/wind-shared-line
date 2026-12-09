"""Write example Game 3 per-owner / per-window action logs from the pinned engine (B @ 59fbe09).

Closes the "saved Game 3 actions" gap: the committed fleet outputs store only episode aggregates.
For each example arm, the logged run is checked against the unmodified engine's metric vector
(exact equality required) before the CSV is written.

Usage: python3 -I code/write_example_action_logs.py --pinned code/pinned_B_59fbe09 --out experiment_results/action_logs
"""
import argparse, csv, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

EXAMPLES = [
    # (file stem, arm tuple, rep, seed, note)
    ('B74_stationary_D2_belief_rep0', ('belief', 'D2', 'stationary', 50, 50, 1200), 0, 20261210, 'B74 stationary, D2, belief learners, first seed'),
    ('B74_stationary_D0_belief_rep0', ('belief', 'D0', 'stationary', 50, 50, 1200), 0, 20261210, 'B74 stationary, D0, same seed (paired with D2 file)'),
    ('B74_nominal_D2_truth_rep0', ('truth', 'D2', 'stationary', 50, 50, 1200), 0, 20261210, 'B74 nominal honest, D2, same seed'),
    ('B77_switch_belief_rep0', ('belief', 'D0', 'defense-switch', 50, 50, 1200), 0, 20261210, 'B77 D0 to D2 at window 26, belief learners'),
]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--pinned', required=True); ap.add_argument('--out', required=True)
    a = ap.parse_args()
    sys.path.insert(0, str(HERE)); sys.path.insert(0, a.pinned)
    import fleet_logged as fl
    fleet = fl.bind(a.pinned)
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    index = []
    for stem, arm, rep, seed, note in EXAMPLES:
        recs = []
        m_log, t_log = fl.episode(arm, rep, seed, records=recs)
        m_ref, t_ref = fleet.episode(arm, rep, seed)
        assert m_log == m_ref and t_log == t_ref, stem
        owners = [r for r in recs if r['kind'] == 'owner']
        windows = [r for r in recs if r['kind'] == 'window']
        for name, rows in (('owners', owners), ('windows', windows)):
            keys = [k for k in rows[0] if k != 'kind']
            with open(out / f'{stem}_{name}.csv', 'w', newline='') as f:
                w = csv.DictWriter(f, fieldnames=keys, extrasaction='ignore'); w.writeheader(); w.writerows(rows)
        index.append(dict(stem=stem, arm=list(arm), rep=rep, seed=seed, note=note,
                          owner_rows=len(owners), window_rows=len(windows),
                          equals_unmodified_engine=True,
                          episode_unrecovered=m_ref[1], episode_raw=m_ref[0], episode_violations=m_ref[3],
                          episode_audits=m_ref[4], episode_unused_mwh=m_ref[7]))
    (out / 'INDEX.json').write_text(json.dumps(index, indent=1))
    print(json.dumps(index, indent=1))


if __name__ == '__main__':
    main()
