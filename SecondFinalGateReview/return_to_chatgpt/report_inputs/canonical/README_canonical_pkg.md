# Final report package

- main.pdf: submission version, 8 content pages + 1 references page.
- extended.pdf: identical main + references, then four appendices. Only submit if appendices explicitly exempted from limit; otherwise retain as supplemental.
- report.tex / appendix.tex / fleet_paired.pdf: complete LaTeX sources and figure asset.
- fleet74_paired.csv / make_figure.py: original report figure data and generator (requires pinned B checkout for regeneration).
- FINAL_REVIEW.md: detailed source and requirements audit; FINAL_LOCAL_DELTA.md: remaining handoff.

Build main: `pdflatex -interaction=nonstopmode -halt-on-error report.tex` twice.
Build extended: `pdflatex -jobname=extended -interaction=nonstopmode -halt-on-error '\def\ExtendedReport{1}\input{report.tex}'` twice.

The original uploaded report.zip did not contain the actual prototype or final_gate logs. This is a report package, not the runnable wargame archive. The later B81–84 extension has its own pinned source, not covered by the previously reported smoke checks. See audit for exact outstanding confirmations.
