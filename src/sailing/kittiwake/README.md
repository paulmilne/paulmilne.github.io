# Kittiwake 14 series

- `sailplan.py`: estimated sail outlines for the Kittiwake 14, each stretched from its luff to its estimated area (the four working sails total the published 135 sq ft). Writes `sailplan.json`; the same outlines are in `sailing/kittiwake-1-the-boat/sailplan.js`.
- `draw.py`: the sail plan drawing used as the Part 1 thumbnail.
- `fig_compare.py`: Part 1 comparison of sail area and weight against seven other open boats.
- `fig_gaff.py`: Part 2 drag angle of the gaff main against a Bermudan main of the same area (simple wing model).

Run with `python3 <script>` from this folder; matplotlib, Inter font.
- `kw_vpp.py`: Part 3. Runs `../vpp.py` (the J/109 velocity prediction program) for the Kittiwake and five boats with RYA Portsmouth Numbers, fits one scale factor from course time to Portsmouth Number and writes `kittiwake3.json` (about 3 minutes on two cores).
- `kw_sens.py kittiwake3.json`: sensitivity of the Kittiwake's estimate to the guessed inputs (adds to the same file).
- `fig_part3.py kittiwake3.json`: Part 3 figures and `polar3.json` for the interactive polar.
