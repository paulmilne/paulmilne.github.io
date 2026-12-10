"""Builds world/limits-2-simulator/world3.js: the generated World3-03 engine (world3_engine.js), observed world data
for the overlay, and the interface (sim_template.js). Run from src/world3 after gen_js.py and part1.py."""
import json, os, numpy as np, pandas as pd
OUTD = '../../world/limits-2-simulator/'; os.makedirs(OUTD, exist_ok=True)
D = 'data/'
def wb(code):
    d = json.load(open(f'{D}wb_{code}.json'))[1]; return pd.Series({int(x['date']): x['value'] for x in d if x['value'] is not None}).sort_index()
pop = wb('SP.POP.TOTL'); le = wb('SP.DYN.LE00.IN'); ind = wb('NV.IND.TOTL.KD')
kc = pd.read_csv(D + 'owid_calories.csv'); kc = kc[kc.entity == 'World'].set_index('year').daily_calories
co2 = pd.read_csv(D + 'noaa_co2_mlo.csv', comment='#').set_index('year')['mean']; co2.index = co2.index.astype(int)
h = pd.read_csv(D + 'hdr25.csv', encoding='latin1'); h = h[h.iso3 == 'ZZK.WORLD'].iloc[0]
hdi = pd.Series({int(c[4:]): float(h[c]) for c in h.index if c.startswith('hdi_') and c[4:].isdigit()})
def ser(s, scale=1.0): s = s.dropna(); return {'year': [int(y) for y in s.index], 'value': [round(float(v) * scale, 6) for v in s.values]}
ipc = (ind / pop).dropna()
obs = {'pop': ser(pop), 'le': ser(le), 'fpc': ser(kc), 'iopc': ser(ipc), 'ppolx': ser(co2 - 297), 'hwi': ser(hdi)}
DATA = {'obs': obs, 'pop2025': float(pop.loc[2025]), 'iopcGrowth1925': round(100 * (ipc.loc[2025] / ipc.loc[2019] - 1), 1)}
eng = open('world3_engine.js').read().replace("if (typeof module !== 'undefined') module.exports = { w3Run, W3_DEFAULTS };", "export { w3Run, W3_DEFAULTS };")
eng = eng.replace('function w3Run(', 'function w3Run(')
js = eng + '\nconst DATA = ' + json.dumps(DATA, separators=(',', ':')) + ';\n' + open('sim_template.js').read()
open(OUTD + 'world3.js', 'w').write(js); print('world3.js', len(js) // 1024, 'kB')
