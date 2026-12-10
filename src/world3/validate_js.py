"""Checks the generated JavaScript engine against PyWorld3-03 for several scenarios: largest relative difference
across all 179 variables and all half-year steps 1900-2100. Writes derived/js_validation.json. Run from src/world3."""
import sys, glob, json, subprocess, numpy as np
sys.path.insert(0, glob.glob('data/PyWorld3-03-*')[0])
from pyworld3 import World3
from model03 import SCEN, NEVER
res = {}
for name in ['S1', 'S2', 'S6', 'S9', 'R23']:
    pol, con = SCEN[name]
    kw = dict(dt=0.5, year_max=2100, pyear=NEVER, pyear_res_tech=NEVER, pyear_pp_tech=NEVER, pyear_fcaor=NEVER, pyear_y_tech=NEVER); kw.update(pol)
    w = World3(**kw); w.init_world3_constants(**con); w.init_world3_variables(); w.set_world3_table_functions(); w.set_world3_delay_functions(); w.run_world3(fast=False)
    ov = dict(pol, **con)
    js = subprocess.run(['node', '-e', "const {w3Run}=require('./world3_engine.js'); const V=w3Run(" + json.dumps(ov) + "); const o={}; for (const a in V) o[a]=Array.from(V[a]).map(x=>Number.isFinite(x)?x:String(x)); console.log(JSON.stringify(o))"], capture_output=True, text=True, check=True)
    J = json.loads(js.stdout); worst = (0, None, None); extra = {}
    for a, arr in J.items():
        p = getattr(w, a); q = np.array([float(x) for x in arr])
        both_nan = np.isnan(p) & np.isnan(q); py_only_nan = np.isnan(p) & ~np.isnan(q)
        extra[a] = extra.get(a, 0) + int(py_only_nan.sum())
        d = np.where(both_nan | py_only_nan, 0, np.abs(p - q) / np.maximum(np.abs(p), 1e-300)); d = np.where(np.isnan(d), np.inf, d)
        i = int(np.argmax(d))
        if d[i] > worst[0]: worst = (float(d[i]), a, float(w.time[i]))
    res[name] = {'max_rel_diff': worst[0], 'variable': worst[1], 'year': worst[2], 'n_variables': len(J),
                 'values_nan_in_python_only': {a: c for a, c in extra.items() if c}}
    print(name, res[name])
json.dump(res, open('derived/js_validation.json', 'w'), indent=1)
