#!/bin/sh
# Put the FINAL submitted report (after the team's pdfLaTeX build) into the prototype archive and re-hash it.
# Replaces report/report.pdf, report/report.tex and (optionally) report/appendix.tex; regenerates SHA256SUMS; re-zips;
# then checks every hash from a fresh unzip. Nothing else in the archive changes.
# Usage: sh code/finalize_prototype_report.sh <Wargame_Prototype_v2.zip> <final report.pdf> <final report.tex> [<final appendix.tex>] <output zip>
set -eu
[ $# -ge 4 ] || { echo "usage: $0 <v2 zip> <report.pdf> <report.tex> [<appendix.tex>] <out zip>"; exit 2; }
ZIP=$(cd "$(dirname "$1")" && pwd)/$(basename "$1"); PDF=$(cd "$(dirname "$2")" && pwd)/$(basename "$2"); TEX=$(cd "$(dirname "$3")" && pwd)/$(basename "$3")
if [ $# -eq 5 ]; then APP=$(cd "$(dirname "$4")" && pwd)/$(basename "$4"); OUTZ=$5; else APP=; OUTZ=$4; fi
case "$OUTZ" in /*) ;; *) OUTZ=$PWD/$OUTZ;; esac
W=$(mktemp -d); cd "$W"; unzip -q "$ZIP"; cd Wargame_Prototype
shasum -a 256 -c SHA256SUMS > /dev/null && echo "input archive hashes ok"
cp "$PDF" report/report.pdf; cp "$TEX" report/report.tex; [ -n "$APP" ] && cp "$APP" report/appendix.tex
find . -type f ! -name SHA256SUMS ! -path './smoke_out/*' ! -name .DS_Store | sed 's|^\./||' | LC_ALL=C sort | while IFS= read -r f; do shasum -a 256 "$f"; done > SHA256SUMS
cd "$W"; rm -f "$OUTZ"; zip -qrX "$OUTZ" Wargame_Prototype -x '*/.DS_Store' '*/__pycache__/*'
V=$(mktemp -d); cd "$V"; unzip -q "$OUTZ"; cd Wargame_Prototype; shasum -a 256 -c SHA256SUMS > /dev/null && echo "output archive hashes ok ($(wc -l < SHA256SUMS | tr -d ' ') files)"
cmp report/report.pdf "$PDF" && echo "report/report.pdf is the final report"
shasum -a 256 "$OUTZ"
rm -rf "$W" "$V"
