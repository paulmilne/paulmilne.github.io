# Data modules for the Part 6 interactives.
import json, numpy as np, pandas as pd
R = json.load(open('part6_data.json')); A = json.load(open('part6a_results.json')); B = json.load(open('part6b_results.json'))
NAME = {'USA': 'United States', 'GBR': 'United Kingdom', 'DEU': 'Germany', 'FRA': 'France', 'ITA': 'Italy', 'ESP': 'Spain', 'NLD': 'Netherlands', 'SWE': 'Sweden', 'CAN': 'Canada', 'AUS': 'Australia', 'JPN': 'Japan', 'KOR': 'South Korea'}
pew = pd.read_csv('part6_pew_pip.csv').set_index('iso3')
def s(d, y0=1970, y1=2025, k=1.0, nd=2):
    return [[int(y), round(k * v, nd)] for y, v in sorted(((int(a), b) for a, b in d.items()), key=lambda t: t[0]) if y0 <= y <= y1 and v is not None]
# PPP conversion: WID incomes are in constant 2025 local currency; divide by the 2025 PPP rate (local currency per US$)
ISO2 = {'USA': 'US', 'GBR': 'GB', 'DEU': 'DE', 'FRA': 'FR', 'ITA': 'IT', 'ESP': 'ES', 'NLD': 'NL', 'SWE': 'SE', 'CAN': 'CA', 'AUS': 'AU', 'JPN': 'JP', 'KOR': 'KR'}
_w = pd.read_csv('data6/wid_west.csv', sep=';'); _x = _w[(_w.variable == 'xlcusp999i') & (_w.year == 2025)].set_index('country').value
PPP = {i: float(_x[ISO2[i]]) for i in NAME}
W = {}
for i in NAME:
    med = R['median'][i]; b = med['2000']
    pr, aw = R['prod_hour'][i], R['avwage'][i]
    W[i] = {'name': NAME[i],
            'median': s({y: 100 * v / b for y, v in med.items()}, 1980, 2024, 1, 1),
            'medusd': s({y: v / PPP[i] for y, v in med.items()}, 1980, 2024, 1, 0),
            'gic80': [None if v is None else round(v, 2) for v in R['gic'][i]['adiinc992j_1980_2024']['p']], 'gic07': [None if v is None else round(v, 2) for v in R['gic'][i]['adiinc992j_2007_2024']['p']],
            'top1_80': R['gic'][i]['adiinc992j_1980_2024']['top1'], 'top1_07': R['gic'][i]['adiinc992j_2007_2024']['top1'],
            'wealth': s(R['wealth_ratio'][i]['wpweal999i'], 1970, 2024, 100, 0),
            'house': s(R['house_pti'][i], 1980, 2025, 1, 1),
            'prod': s({y: 100 * v / pr['1995'] for y, v in pr.items()}, 1995, 2024, 1, 1), 'wage': s({y: 100 * v / aw['1995'] for y, v in aw.items()}, 1995, 2025, 1, 1),
            'top1share': s(R['shares'][i]['sptinc992j_p99p100'], 1970, 2024, 100, 1), 'top10wealth': s(R['shares'][i]['shweal992j_p90p100'], 1970, 2024, 100, 1),
            'm': {'med07': A['median_growth'][i]['07_24'], 'med80': A['median_growth'][i]['80_07'], 'top1chg': round(A['shares'][i]['sptinc992j_p99p100'][1] - A['shares'][i]['sptinc992j_p99p100'][0], 1),
                  'wr': round(100 * (R['wealth_ratio'][i]['wpweal999i']['2023'] - R['wealth_ratio'][i]['wpweal999i']['2000'])), 'pti': round(100 * (R['house_pti'][i]['2025'] / R['house_pti'][i]['2000'] - 1)),
                  'worse': int(pew.loc[i, 'worse'])},
            'model': {k: B['model'][i][k] for k in ('q', 'g0824', 'g7090', 'beta80', 'beta24')}}
open('../../economics/capitalism-6a-the-west/west_data.js', 'w').write('export const WEST = ' + json.dumps(W, separators=(',', ':')) + ';\n')
open('../../economics/capitalism-6b-perception/west_data.js', 'w').write('export const WEST = ' + json.dumps(W, separators=(',', ':')) + ';\n')
print(len(json.dumps(W)))
