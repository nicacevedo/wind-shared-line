"""Run experiment 55 configurations from the exported branch and record provenance."""
import hashlib, json, os, subprocess, sys, time
from pathlib import Path

PY = os.environ.get('B_PY', 'python')
SRC = Path(os.environ['B_OPS'])
CF = Path(os.environ.get('CF', Path(__file__).resolve().parents[2]))
OUT = CF / 'results/B_exp55'
LOG = CF / 'logs/B_exp55_runs.log'
COMMIT = '3460693dc81741f0129da4a4f4d7b0320a566549'

configs = [
    ('default_run1', 168, 4),
    ('default_run2', 168, 4),
    ('window_T1', 168, 1),
    ('window_T8', 168, 8),
    ('window_T24', 168, 24),
]
records = []
OUT.mkdir(parents=True, exist_ok=True)
with LOG.open('a', encoding='utf-8') as log:
    log.write(f'# experiment 55 runs; branch upstream/paper/operational-storage {COMMIT}; exported via git archive to {SRC}\n')
    for name, H, T in configs:
        out = OUT / f'55-operational-storage-masking_{name}_H{H}_T{T}.dat'
        cmd = [PY, '-I', str(SRC / 'experiments/55-operational-storage-masking.py'), '--horizon', str(H),
               '--window-hours', str(T), '--runs', '100', '--draws', '100', '--sigma', '1',
               '--seed', '20261207', '--output', str(out)]
        t0 = time.perf_counter()
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=1200)
        wall = time.perf_counter() - t0
        sha = hashlib.sha256(out.read_bytes()).hexdigest() if out.exists() else None
        rec = dict(name=name, command=' '.join(cmd), exit_code=p.returncode, wall_seconds=round(wall, 3),
                   output=str(out), sha256=sha, stdout=p.stdout.strip(), stderr=p.stderr.strip(),
                   branch_commit=COMMIT, started=time.strftime('%Y-%m-%dT%H:%M:%S%z'))
        records.append(rec)
        log.write(json.dumps(rec) + '\n')
        log.flush()
        print(name, p.returncode, round(wall, 2), sha)
runs_json = OUT / 'runs.json'
runs_json.write_text(json.dumps(dict(branch='upstream/paper/operational-storage', branch_commit=COMMIT,
                                     python=PY, runs=records), indent=2) + '\n')
