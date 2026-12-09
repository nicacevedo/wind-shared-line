# Wargame final pass

- `report.pdf`: recommended final report, eight content pages + one reference page.
- `report.tex`: complete LaTeX source, requires `fleet_paired.pdf`.
- `fleet74_paired.csv` and `make_figure.py`: source-checked aggregate transcription and figure/arithmetic verification. Not raw historical/fleet simulation data.
- `FINAL_AUDIT.md`: comparison of the two teammate drafts and combined report; requirement register, provenance and remaining gates.
- `LOCAL_FINAL_GATE.md`: exact controlling prompt for local Claude CLI.
- `aggregate_checks.log`: executed arithmetic checks. `build.log`: LaTeX compilation output.

Build: `python make_figure.py` (NumPy, Matplotlib), then run `pdflatex -interaction=nonstopmode -halt-on-error report.tex` twice. The separate original prototype must be submitted and verified locally; this package is the report, not that prototype. Feedback and complete local execution remain open, as explained in the audit. Do not append audit/proofs to the eight-page PDF.
