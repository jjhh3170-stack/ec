Helper scripts (NOT part of the LTspice submission; do not include in the ZIP).
These are Python cross-check simulations run by the assistant to predict results:
  bias2.py       - DC operating-point solver (Gummel-Poon-ish), QCOURSE params
  sim_ideal.py   - ideal filter AC via ahkab (verified SPICE)
  sim_bjt.py     - BJT small-signal AC via hybrid-pi MNA
  *_result.txt   - their printed output (reference numbers for the report)
Use these numbers to sanity-check your LTspice runs. The grader needs LTspice
logs, not these; keep them in the repo for reference but exclude from the ZIP.
