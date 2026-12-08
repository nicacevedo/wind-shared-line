"""Run selected B experiments, record command, exit code, wall time and sha256."""
# Paths come from environment variables (see COURSE_README.md): B_PY, B_CLONE (repo B @ eb7beea),
# B_OPS (repo B @ 3460693, paper/operational-storage), A_PIN (repo A @ 2c542f3), CF (course_final dir).

import datetime
import os
import hashlib
import json
import shlex
import subprocess
import time
from pathlib import Path

PY = os.environ.get('B_PY', 'python')
CLONE = Path(os.environ['B_CLONE'])
OUT = Path(os.environ.get('CF', Path(__file__).resolve().parents[2]))
INPUT = CLONE / 'results/historical/baseline'
TIMEOUT = 20 * 60

JOBS = [
    ('24-audit-policy', 'B_synthetic', ['--days', '30', '--runs', '100', '--seed', '20261207']),
    ('25-sequential-budget', 'B_synthetic', ['--days', '30', '--runs', '100', '--seed', '20261207']),
    ('39-historical-strategic-response', 'B_historical', ['--input-dir', str(INPUT), '--runs', '100', '--seed', '20261207']),
    ('41-historical-sequential-budget', 'B_historical', ['--input-dir', str(INPUT), '--runs', '100', '--seed', '20261207']),
    ('44-historical-weight-robustness', 'B_historical', ['--input-dir', str(INPUT), '--runs', '100', '--seed', '20261207']),
    ('45-historical-monitor-design', 'B_historical', ['--input-dir', str(INPUT), '--runs', '100', '--seed', '20261207']),
]


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def main():
    records = []
    log = OUT / 'logs' / 'B_runs.log'
    with log.open('w') as lf:
        lf.write(f'# cwd: {CLONE}\n# B commit: {subprocess.check_output(["git", "-C", str(CLONE), "rev-parse", "HEAD"], text=True).strip()}\n')
        lf.write(f'# A (upstream) commit: {subprocess.check_output(["git", "-C", os.environ["A_PIN"], "rev-parse", "HEAD"], text=True).strip()}\n\n')
        for name, sub, extra in JOBS:
            output = OUT / 'results' / sub / f'{name}.dat'
            cmd = [PY, f'experiments/{name}.py', *extra, '--output', str(output)]
            started = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
            t0 = time.monotonic()
            try:
                proc = subprocess.run(cmd, cwd=CLONE, capture_output=True, text=True, timeout=TIMEOUT)
                rc, so, se = proc.returncode, proc.stdout, proc.stderr
            except subprocess.TimeoutExpired as exc:
                rc, so, se = 'timeout', exc.stdout or '', (exc.stderr or '') + '\nTIMEOUT'
            secs = round(time.monotonic() - t0, 3)
            digest = sha256(output) if rc == 0 and output.is_file() else None
            rec = dict(experiment=name, command=shlex.join(cmd), exit_code=rc, seconds=secs,
                       output=str(output), sha256=digest, started_utc=started)
            records.append(rec)
            lf.write(f'## {name}\nstarted_utc: {started}\ncommand: {rec["command"]}\nexit_code: {rc}\nseconds: {secs}\n'
                     f'output: {output}\nsha256: {digest}\n--- stdout ---\n{so}--- stderr ---\n{se}\n\n')
            lf.flush()
            print(name, rc, secs, digest, flush=True)
    (OUT / 'results' / 'B_historical' / 'runs.json').write_text(json.dumps(records, indent=2) + '\n')


if __name__ == '__main__':
    main()
