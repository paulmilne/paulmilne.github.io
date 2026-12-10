"""Loaders and a country-name to ISO code lookup for the World section. Reads data/ (made by get_data.sh)."""
import json, re, os, numpy as np, pandas as pd, warnings
warnings.filterwarnings('ignore')
D = 'data/'
# Names used by the ONS, DESNZ, UN DESA and TeleGeography that need help to match ISO 3166 codes
ALIAS = {'united states of america': 'USA', 'usa': 'USA', 'united states': 'USA', 'south korea': 'KOR', 'korea, rep.': 'KOR',
         'republic of korea': 'KOR', 'russia': 'RUS', 'russian federation': 'RUS', 'iran': 'IRN', 'hong kong': 'HKG',
         'china, hong kong sar': 'HKG', 'taiwan': 'TWN', 'egypt': 'EGY', 'venezuela': 'VEN', 'slovak republic': 'SVK',
         'czech republic': 'CZE', 'czechia': 'CZE', 'turkey': 'TUR', 'türkiye': 'TUR', 'morocco incl. western sahara': 'MAR',
         "china, people's republic of": 'CHN', 'china': 'CHN', 'republic of ireland': 'IRL', 'ireland': 'IRL',
         'republic of ireland [note 3]': 'IRL', 'belgium [note 1]': 'BEL', 'netherlands': 'NLD', 'côte d’ivoire': 'CIV',
         "côte d'ivoire": 'CIV', 'cape verde / cabo verde': 'CPV', 'viet nam': 'VNM', 'vietnam': 'VNM', 'syria': 'SYR',
         'united kingdom': 'GBR', 'united kingdom of great britain and northern ireland': 'GBR', 'congo, dem. rep.': 'COD',
         'congo, rep.': 'COG', 'congo': 'COG', 'tanzania': 'TZA', 'bolivia': 'BOL', 'laos': 'LAO', 'moldova': 'MDA',
         'brunei darussalam': 'BRN', 'macedonia': 'MKD', 'north macedonia': 'MKD', 'kosovo': 'XKX', 'micronesia': 'FSM',
         'saint helena, ascension and tristan da cunha': 'SHN', 'faroe islands': 'FRO', 'isle of man': 'IMN',
         'guernsey': 'GGY', 'jersey': 'JEY', 'gibraltar': 'GIB', 'channel islands': 'CHI', 'curaçao': 'CUW',
         'serbia and montenegro': 'SRB', 'bahamas': 'BHS', 'gambia': 'GMB',
         'palestine': 'PSE', 'iran (islamic republic of)': 'IRN', 'venezuela (bolivarian republic of)': 'VEN', 'bolivia (plurinational state of)': 'BOL', 'china, taiwan province of china': 'TWN', 'china, macao sar': 'MAC', 'venezuela, bolivarian republic': 'VEN', 'united states inc puerto rico': 'USA', 'united states (including puerto rico)': 'USA', 'state of palestine': 'PSE', 'bosnia and herzegovina': 'BIH', 'trinidad and tobago': 'TTO'}
_cache = {}
def iso(name):
    """ISO 3166 alpha-3 code for a country name, or None for regions, totals and residual groups."""
    if name is None or (isinstance(name, float) and np.isnan(name)): return None
    n = re.sub(r'\s*\[note.*?\]', '', str(name)).strip()
    if ',' in n and n.split(',')[0].strip() in ('European Union (EU)', 'European Free Trade Association (EFTA)', 'Other Europe',
                                                 'Americas', 'Americas ', 'Asia', 'Australasia and Oceania', 'Africa'):
        n = n.split(',', 1)[1].strip()
    k = n.lower()
    if k in _cache: return _cache[k]
    code = ALIAS.get(k)
    if code is None and not re.search(r'total|other|residual|institution|organisation|central bank|world|reloads|of which', k):
        try:
            import pycountry
            code = pycountry.countries.lookup(n).alpha_3
        except Exception:
            try:
                import pycountry
                r = pycountry.countries.search_fuzzy(n); code = r[0].alpha_3 if r else None
            except Exception: code = None
    _cache[k] = code; return code

def pinkbook(fname, sheet):
    """Pink Book table with one or more sections ('Table x.y.z: title') of Country x year values. Returns long frame."""
    d = pd.read_excel(D + fname, sheet_name=sheet, header=None)
    out, section, years = [], 'all', None
    for _, r in d.iterrows():
        c0 = str(r.iloc[0])
        if c0.startswith('Table '): section = c0; years = None; continue
        if c0 == 'Country':
            years = {j: int(float(v)) for j, v in enumerate(r.tolist()) if j >= 2 and str(v).replace('.0', '').isdigit()}; continue
        if years and c0 not in ('nan', ''):
            for j, y in years.items():
                out.append((section, c0, y, pd.to_numeric(r.iloc[j], errors='coerce')))
    return pd.DataFrame(out, columns=['section', 'country', 'year', 'value'])

def ons_series(fname):
    d = pd.read_csv(D + fname, header=None, skiprows=8); d = d[d[0].astype(str).str.fullmatch(r'\d{4}')]
    return pd.Series(d[1].astype(float).values, index=d[0].astype(int).values)

def hhi(shares):
    s = np.asarray(shares, float); s = s[s > 0] / s[s > 0].sum(); return float((s ** 2).sum())

def save(name, res):
    def conv(o):
        if isinstance(o, (np.integer,)): return int(o)
        if isinstance(o, (np.floating,)): return float(o)
        raise TypeError(type(o))
    json.dump(res, open(name, 'w'), indent=1, default=conv)
