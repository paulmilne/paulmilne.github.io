# Sinclair Scientific: supporting code

Code behind the two posts *The Sinclair Scientific, Part 1: A Scientific
Calculator on a Four-Function Chip* and *Part 2: Scientific Functions in 320
Instructions* (`electronics/sinclair-1-kit-and-chip`, `electronics/sinclair-2-functions`).

The posts run `sinclair.js`, a register-level model of the calculator, in the
browser. The files here check that model against the original program and build
the data for Part 2.

| File | Role |
|---|---|
| `tms0805.py` | Instruction-level emulator of the TMS0805. Needs the ROM transcription from Ken Shirriff's simulator, which is not included: `git clone https://github.com/shirriff/TICalculatorJSSimulator` and set `SINCLAIR_ROM` to its `sourceCode_sinclair.js` (GPL v2). |
| `gen_ref.py` | Runs 4,200 calculations through the emulator and writes `ref_cases.json`. Takes about two minutes. |
| `test_model.mjs` | Runs the same key sequences through `sinclair.js` and compares the displays (all 4,200 agree) and instruction counts. |
| `build_data.mjs` | Writes `sinclair_data.json` for Part 2: 401 inputs per function through the model. |
| `analysis.mjs` | The numerical checks quoted in Part 2. |

```sh
cp ../../electronics/sinclair-2-functions/sinclair.js .
export SINCLAIR_ROM=TICalculatorJSSimulator/sourceCode_sinclair.js
python3 gen_ref.py && node test_model.mjs
node build_data.mjs ../../electronics/sinclair-2-functions/sinclair_data.json
node analysis.mjs
```
