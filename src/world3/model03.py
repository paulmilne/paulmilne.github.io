"""Runs World3-03 (Meadows et al. 2004, via PyWorld3-03) for the 2004 scenarios and the Nebel et al. (2024)
recalibration, and writes the main variables to derived/w3_03_<scenario>.csv. Run from src/world3."""
import sys, os, tarfile, glob, json, numpy as np, pandas as pd
src = glob.glob('data/PyWorld3-03-*')
if not src:
    tarfile.open('data/pyworld3_03.tar.gz').extractall('data'); src = glob.glob('data/PyWorld3-03-*')
sys.path.insert(0, src[0])
from pyworld3 import World3
os.makedirs('derived', exist_ok=True)
NEVER = 4000
# 2004 scenarios (Limits to Growth: The 30-Year Update, ch. 4-7); policies start in 2002
T = dict(pyear_pp_tech=2002, pyear_y_tech=2002, pyear=2002, pyear_res_tech=2002)  # pollution, yield, land erosion, resources
SCEN = {
    'S1': ({}, {}),
    'S2': ({}, dict(nri=2e12)),
    'S3': (dict(pyear_pp_tech=2002), dict(nri=2e12)),
    'S4': (dict(pyear_pp_tech=2002, pyear_y_tech=2002), dict(nri=2e12)),
    'S5': (dict(pyear_pp_tech=2002, pyear_y_tech=2002, pyear=2002), dict(nri=2e12)),
    'S6': (T, dict(nri=2e12)),
    'S7': ({}, dict(nri=2e12, zpgt=2002, fcest=2002)),
    'S8': ({}, dict(nri=2e12, zpgt=2002, fcest=2002, iet=2002, iopcd=350)),
    'S9': (T, dict(nri=2e12, zpgt=2002, fcest=2002, iet=2002, iopcd=350)),
    # Nebel, Kling, Willamowski and Schell (2024), Table 2, applied to the model defaults
    'R23': ({}, dict(alic1=15.24, alic2=15.24, pptd=116.38, hsid=38.24, lpd=33.84, ppgf1=1.53, lfpf=1.02, alln=1351.20, palt=4.22e9,
                     nri=1.30e12, imti=11.06, imef=0.11017, pl=0.10405, frpm=0.020668, sfpc=233.69, faipm=0.000944, sd=0.0604,
                     mtfn=9.45, amti=0.7687, sad=13.38, fspd=0.61, uildt=0.53)),
}
VARS = ['pop', 'cbr', 'cdr', 'le', 'io', 'iopc', 'f', 'fpc', 'so', 'sopc', 'ppolx', 'nr', 'nrfr', 'nrur', 'hwi', 'ef', 'ciopc', 'al', 'ly', 'tf']
def run(policy, consts, dt=0.5, ymax=2100):
    kw = dict(dt=dt, year_max=ymax, pyear=NEVER, pyear_res_tech=NEVER, pyear_pp_tech=NEVER, pyear_fcaor=NEVER, pyear_y_tech=NEVER)
    kw.update(policy)
    w = World3(**kw); w.init_world3_constants(**consts); w.init_world3_variables(); w.set_world3_table_functions()
    w.set_world3_delay_functions(); w.run_world3(fast=False)
    df = pd.DataFrame({v: getattr(w, v) for v in VARS if hasattr(w, v)}, index=pd.Index(w.time, name='year'))
    return df[df.index == np.round(df.index)]
if __name__ == '__main__':
    out = {}
    for k, (pol, con) in SCEN.items():
        df = run(pol, con); df.to_csv(f'derived/w3_03_{k}.csv'); out[k] = df
        print(k, 'pop peak %d %.2fbn' % (df['pop'].idxmax(), df['pop'].max() / 1e9), 'iopc peak %d' % df.iopc.idxmax(), 'pop2100 %.2f' % (df['pop'].iloc[-1] / 1e9))
