'use strict';
// Compare rerun outputs against committed outputs: sha256, then per-column (CSV), per-leaf-key (JSON), per-block-column (.dat) numeric diffs.
const fs = require('node:fs'), path = require('node:path'), crypto = require('node:crypto');
const [committedDir, rerunDir, outCsv, detailCsv] = process.argv.slice(2);
const sha = f => crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex');
const isNum = v => v !== '' && v !== null && !Number.isNaN(Number(v));
const q = s => /[",\n]/.test(String(s)) ? '"' + String(s).replace(/"/g, '""') + '"' : String(s);

function cmpVals(acc, field, a, b) {
  const d = acc[field] || (acc[field] = { n: 0, differ: 0, maxAbs: 0, maxRel: 0, nonNum: 0, intDiffer: 0 });
  d.n++;
  if (String(a) === String(b)) return;
  d.differ++;
  if (isNum(a) && isNum(b)) {
    const x = Number(a), y = Number(b), abs = Math.abs(x - y), rel = abs / Math.max(Math.abs(x), Math.abs(y), 1e-300);
    d.maxAbs = Math.max(d.maxAbs, abs); d.maxRel = Math.max(d.maxRel, rel);
    if (Number.isInteger(x) && Number.isInteger(y)) d.intDiffer++;
  } else d.nonNum++;
}
function flatten(o, p, out) {
  if (o !== null && typeof o === 'object') { for (const [k, v] of Object.entries(o)) flatten(v, p ? p + '.' + k : k, out); }
  else out[p] = o;
  return out;
}
const keyOf = p => p.replace(/\.\d+(?=\.|$)/g, '[]');

const rows = [], detail = [];
for (const f of fs.readdirSync(rerunDir).sort()) {
  const A = path.join(committedDir, f), B = path.join(rerunDir, f);
  if (!fs.existsSync(A)) { rows.push([f, '', sha(B), false, 'no committed counterpart']); continue; }
  const ha = sha(A), hb = sha(B);
  if (ha === hb) { rows.push([f, ha, hb, true, 'byte-identical']); continue; }
  const acc = {}; let shape = '';
  const ta = fs.readFileSync(A, 'utf8'), tb = fs.readFileSync(B, 'utf8');
  if (f.endsWith('.csv')) {
    const pa = ta.trim().split('\n').map(l => l.split(',')), pb = tb.trim().split('\n').map(l => l.split(','));
    if (pa[0].join() !== pb[0].join() || pa.length !== pb.length) shape = 'HEADER/ROWCOUNT MISMATCH; ';
    const keys = pa[0];
    for (let r = 1; r < Math.min(pa.length, pb.length); r++) keys.forEach((k, i) => cmpVals(acc, k, pa[r][i], pb[r][i]));
    shape += `${pa.length - 1} rows x ${keys.length} cols; `;
  } else if (f.endsWith('.json')) {
    const fa = flatten(JSON.parse(ta), '', {}), fb = flatten(JSON.parse(tb), '', {});
    const ka = Object.keys(fa), kb = Object.keys(fb);
    if (ka.join() !== kb.join()) shape = 'KEY SET MISMATCH; ';
    for (const k of ka) cmpVals(acc, keyOf(k), fa[k], fb[k]);
    shape += `${ka.length} leaves; `;
  } else {
    // .dat: blocks separated by blank lines; compare token-wise by block header and column index
    const ba = ta.split(/\n\n+/), bb = tb.split(/\n\n+/);
    if (ba.length !== bb.length) shape = 'BLOCK COUNT MISMATCH; ';
    ba.forEach((blk, bi) => {
      const la = blk.trim().split('\n'), lb = (bb[bi] || '').trim().split('\n');
      const hdr = la[0].startsWith('#') ? la[0] : `block${bi}`;
      const cols = hdr.replace(/^#\s*/, '').split(/\s+/);
      for (let r = 1; r < la.length; r++) {
        const xa = la[r].split(/\s+/), xb = (lb[r] || '').split(/\s+/);
        xa.forEach((v, i) => cmpVals(acc, `[${hdr}] ${cols[i] || 'col' + i}`, v, xb[i]));
      }
    });
    shape += `${ba.length} blocks; `;
  }
  let worstAbs = 0, worstRel = 0, nd = 0, nn = 0, ni = 0, worstField = '';
  for (const [k, d] of Object.entries(acc)) {
    detail.push([f, k, d.n, d.differ, d.maxAbs, d.maxRel, d.nonNum, d.intDiffer]);
    nd += d.differ; nn += d.nonNum; ni += d.intDiffer;
    if (d.maxAbs > worstAbs) { worstAbs = d.maxAbs; worstField = k; }
    worstRel = Math.max(worstRel, d.maxRel);
  }
  const verdict = nn === 0 && ni === 0 && worstRel < 1e-12 ? 'numerically equal (floating-point last-digit only)' : 'DIFFERS';
  rows.push([f, ha, hb, false, `${verdict}; ${shape}${nd} differing values; max abs diff ${worstAbs.toExponential(3)} (field ${worstField}); max rel diff ${worstRel.toExponential(3)}; non-numeric mismatches ${nn}; integer-valued mismatches ${ni}`]);
}
fs.writeFileSync(outCsv, 'file,committed_sha256,rerun_sha256,identical,note\n' + rows.map(r => r.map(q).join(',')).join('\n') + '\n');
fs.writeFileSync(detailCsv, 'file,field,n_values,n_differ,max_abs_diff,max_rel_diff,nonnumeric_mismatches,integer_mismatches\n' + detail.map(r => r.map(q).join(',')).join('\n') + '\n');
for (const r of rows) console.log(r[0], r[3], r[4]);
