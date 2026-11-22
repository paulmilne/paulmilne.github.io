# Data for the Part 1 development explorer: four indicators for a set of countries, annual where available, 1900–latest.
import json, pandas as pd
gd = pd.read_csv('data/gdppc_maddison.csv'); le = pd.read_csv('data/life_expectancy.csv'); cm = pd.read_csv('data/child_mortality.csv'); ep = pd.read_csv('data/extreme_poverty.csv')
pc = ep.columns[3]
C = ['World', 'United Kingdom', 'United States', 'China', 'India', 'South Korea', 'North Korea', 'Japan', 'Germany', 'France', 'Sweden', 'Poland', 'Ukraine', 'Russia',
     'Chile', 'Argentina', 'Venezuela', 'Brazil', 'Mexico', 'Vietnam', 'Bangladesh', 'Indonesia', 'Nigeria', 'Ethiopia', 'Kenya', 'Botswana', 'Zimbabwe', 'Cuba', 'Singapore', 'Ireland']
EVENTS = {'China': [[1978, 'market reforms begin']], 'India': [[1991, 'liberalisation']], 'Vietnam': [[1986, 'Đổi Mới reforms']], 'Chile': [[1975, 'market reforms']],
          'Venezuela': [[1999, 'Chávez elected'], [2007, 'nationalisations']], 'Poland': [[1990, 'shock therapy']], 'Russia': [[1992, 'transition']], 'Ukraine': [[1991, 'independence']],
          'United Kingdom': [[1945, 'welfare state'], [1979, 'Thatcher']], 'United States': [[1933, 'New Deal'], [1981, 'Reagan']], 'Zimbabwe': [[2000, 'land seizures']],
          'South Korea': [[1961, 'export-led growth']], 'Ireland': [[1987, 'social partnership, low corporate tax']], 'Cuba': [[1959, 'revolution']], 'Ethiopia': [[1991, 'Derg falls']]}
def s(d, col, e, y0=1900):
    x = d[(d.entity == e) & (d.year >= y0)][['year', col]].dropna(); return [[int(a), round(float(b), 3)] for a, b in x.values]
out = {'countries': C, 'events': EVENTS, 'data': {e: {'gdp': s(gd, 'gdp_per_capita', e), 'life': s(le, 'life_expectancy_0', e), 'child': s(cm, 'child_mortality_rate', e), 'poverty': s(ep, pc, e, 1980)} for e in C}}
for e in C:
    if not out['data'][e]['gdp']: print('missing gdp', e)
open('../../economics/capitalism-1-what-it-delivered/dev_data.js', 'w').write('export const DEV = ' + json.dumps(out, separators=(',', ':')) + ';\n')
import os; print(os.path.getsize('../../economics/capitalism-1-what-it-delivered/dev_data.js'))
