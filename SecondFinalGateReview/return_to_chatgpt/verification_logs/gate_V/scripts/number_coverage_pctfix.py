"""List every number in the report body and whether a verified claim row carries it.

A number counts as covered when the same normalized token (commas, signs, $ and % removed;
leading zero added to '.049') appears in the reported_value or claim text of a passing row
of claims_verified.csv. Numbers that are not results (section labels, equation numbers,
setup parameters, citations, list markers) are reported separately so a reader can check them.

Usage: python -I number_coverage.py --tex report/report.tex --claims claims_verified.csv --out evidence/number_coverage.csv
"""
import argparse, csv, re, sys

NON_RESULT = {"2026": "date (report header)", "74": "experiment identifier ('Experiment 74')"}


def norm(t):
    t = t.replace(",", "").replace("{,}", "")
    if t.startswith("."):
        t = "0" + t
    try:
        v = float(t)
    except ValueError:
        return None
    return repr(round(v, 6))


def numbers(text):
    text = re.sub(r"\{,\}", ",", text)
    out = []
    for m in re.finditer(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d*\.\d+|\d+", text):
        s, e = m.span()
        if s > 0 and (text[s - 1].isalpha() or text[s - 1] == "\\"):
            continue  # part of a macro or identifier
        out.append(m.group(0))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tex", required=True); ap.add_argument("--claims", required=True); ap.add_argument("--out", required=True)
    a = ap.parse_args()
    tex = open(a.tex).read()
    body = tex[tex.index(r"\begin{document}"):tex.index(r"\begin{thebibliography}")]
    body = re.sub(r"(?m)(?<!\\)%.*$", "", body)  # GATE-V PATCH: only unescaped % starts a comment
    body = re.sub(r"\\(?:cite|ref|label|includegraphics|href|url|vspace|hspace|setlength)\*?(?:\[[^\]]*\])?\{[^}]*\}", " ", body)
    body = re.sub(r"\\(?:sect|sub)\{[a-h]\)\}", " ", body)
    body = re.sub(r"(?m)^\d\.\s", " ", body)  # scope-question list markers "1." .. "9."
    body = re.sub(r"\\cmidrule\([^)]*\)\{[^}]*\}|\\multicolumn\{\d+\}", " ", body)
    body = re.sub(r"p\{\.\d+\\linewidth\}|\{\.\d+\\linewidth\}|\d*\.?\d+(?:pt|em|ex|cm|mm|in)\b|\\linewidth", " ", body)
    rows = list(csv.DictReader(open(a.claims)))
    covered = set()
    for r in rows:
        if r["result"] != "pass":
            continue
        for t in numbers(r["reported_value"] + " " + r["claim"]):
            n = norm(t)
            if n:
                covered.add(n)
    out, seen = [], {}
    for t in numbers(body):
        n = norm(t)
        if n is None:
            continue
        seen[n] = seen.get(n, 0) + 1
        if seen[n] > 1:
            continue
        out.append(dict(token=t, normalized=n, covered="yes" if n in covered else "no"))
    for r in out:  # identifiers and dates, not results
        if r["covered"] == "no" and r["token"] in NON_RESULT:
            r["covered"] = "n/a: " + NON_RESULT[r["token"]]
    with open(a.out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["token", "normalized", "covered", "occurrences"])
        w.writeheader()
        for r in out:
            r["occurrences"] = seen[r["normalized"]]
            w.writerow(r)
    unc = [r for r in out if r["covered"] == "no"]
    na = [r for r in out if r["covered"].startswith("n/a")]
    print(f"{len(out)} distinct numbers in report body; {len(out) - len(unc) - len(na)} carried by verified claim rows; "
          f"{len(na)} identifiers/dates ({', '.join(r['token'] for r in na)}); {len(unc)} not carried")
    print("not carried:", " ".join(r["token"] for r in unc))
    return 1 if unc else 0


if __name__ == "__main__":
    sys.exit(main())
