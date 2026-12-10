"""Shared loaders for the population series. Reads data/derived/ (made by prep.py)."""
import json, pandas as pd, numpy as np
D = 'data/derived/'

def npp_components():
    """2024-based principal projection, UK, components of change by year (thousands), year = year ending mid-year."""
    d = pd.read_csv(D + 'npp_ppp_components.csv', header=None)
    d = d.set_index(0).T
    d = d.rename(columns=lambda c: str(c).strip())
    d['year'] = d['Components'].astype(str).str[:4].astype(int)
    d = d.set_index('year').drop(columns='Components').apply(pd.to_numeric, errors='coerce')
    return d.dropna(subset=['Births'])

def history():
    """UK population (thousands, mid-year) with natural change and net international migration (thousands, year to mid-year
    from 2012; calendar years before), 1871-2025."""
    p = pd.read_csv(D + 'pop_uk.csv').set_index('year')['pop'] / 1e3
    v = pd.read_csv(D + 'vital_uk.csv').set_index('year'); m = pd.read_csv(D + 'migration_long.csv').set_index('year')
    c = pd.read_csv(D + 'components_mye.csv').set_index('year')
    df = pd.DataFrame({'pop': p, 'births': v.births / 1e3, 'deaths': v.deaths / 1e3, 'nm': m.net})
    df.loc[2012:2025, 'births'] = c.births / 1e3; df.loc[2012:2025, 'deaths'] = c.deaths / 1e3
    df.loc[2012:2025, 'nm'] = c.international_net / 1e3
    df['nc'] = df.births - df.deaths
    return df

def save(name, res):
    def conv(o):
        if isinstance(o, (np.integer,)): return int(o)
        if isinstance(o, (np.floating,)): return float(o)
        raise TypeError(type(o))
    json.dump(res, open(name, 'w'), indent=1, default=conv)
    for k, v in res.items(): print(f'{k}: {v}')
