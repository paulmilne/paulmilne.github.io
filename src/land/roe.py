"""Link HM Land Registry's overseas companies file (OCOD) to the Register of Overseas Entities (Companies House), and
classify the registered beneficial owners behind each title. Reads data/raw/OCOD_FULL_*.csv, data/roe_entities.csv and
data/roe_owners.jsonl.gz (made by ch_filter.py). Returns tidy tables used by part2.py; run directly to print diagnostics."""
import os, re, json, numpy as np, pandas as pd

SUFFIX = [r'LIMITED', r'LTD', r'INCORPORATED', r'INC', r'CORPORATION', r'CORP', r'COMPANY', r'CO', r'S\.?A\.?R\.?L', r'SARL',
          r'S\.?A', r'B\.?V', r'N\.?V', r'GMBH', r'AG', r'LLC', r'L\.?L\.?C', r'L\.?P', r'LP', r'PLC', r'PTE', r'SA', r'SPA',
          r'S\.?P\.?A', r'AB', r'AS', r'A/S', r'OY', r'KG', r'SE', r'SRL', r'BV', r'NV', r'LLP']
SUF = re.compile(r'(\s+(' + '|'.join(SUFFIX) + r')\.?)+$')


def norm(s):
    """Upper case, '&' to AND, drop punctuation and 'THE', and strip trailing legal-form words, so that
    'The Acme Holdings Ltd.' and 'ACME HOLDINGS LIMITED' compare equal."""
    s = str(s).upper().replace('&', ' AND ')
    s = re.sub(r'[\.,\'"()\-/]', ' ', s); s = re.sub(r'\s+', ' ', s).strip()
    s = re.sub(r'^THE ', '', s)
    for _ in range(2): s = SUF.sub('', s).strip()
    return s


def load(R='data/raw/'):
    f = sorted(x for x in os.listdir(R) if x.upper().startswith('OCOD_FULL'))[-1]
    oc = pd.read_csv(R + f, dtype=str, keep_default_na=False, encoding='latin-1')
    oc = oc[oc.Tenure.isin(['Freehold', 'Leasehold'])].reset_index(drop=True)
    ent = pd.read_csv('data/roe_entities.csv', dtype=str, keep_default_na=False)
    own = pd.read_json('data/roe_owners.jsonl.gz', lines=True, dtype=False)
    return oc, ent, own


def match(oc, ent):
    """For every title, the OE number of each of its up to four proprietors (by normalised current or previous name).
    Names shared by more than one entity are matched only if the country of incorporation also agrees."""
    names = []
    for c in [c for c in ent.columns if c.endswith('CompanyName')]:
        names.append(pd.DataFrame({'key': ent[c].map(norm), 'oe': ent.CompanyNumber, 'ctry': ent.CountryOfOrigin.str.upper(),
                                   'current': c == 'CompanyName'}))
    nm = pd.concat(names); nm = nm[nm.key != '']
    nm = nm.sort_values('current', ascending=False).drop_duplicates(['key', 'oe'])
    uniq = nm.groupby('key').oe.nunique()
    one = nm[nm.key.map(uniq) == 1].drop_duplicates('key').set_index('key').oe
    multi = nm[nm.key.map(uniq) > 1]
    ctry_alias = {'BRITISH VIRGIN ISLANDS': 'VIRGIN ISLANDS, BRITISH'}
    out = pd.DataFrame(index=oc.index)
    for i in range(1, 5):
        k = oc[f'Proprietor Name ({i})'].map(norm)
        c = oc[f'Country Incorporated ({i})'].str.strip().str.upper().replace(ctry_alias)
        m = k.map(one)
        amb = m.isna() & k.isin(multi.key)
        if amb.any():
            mm = multi.drop_duplicates(['key', 'ctry']).set_index(['key', 'ctry']).oe
            m[amb] = [mm.get((a, b), np.nan) for a, b in zip(k[amb], c[amb])]
        out[f'oe{i}'] = m.where(k != '')
        out[f'has{i}'] = k != ''
    return out


def nationalities(s):
    if not isinstance(s, str) or not s.strip(): return []
    parts = re.split(r'[,/;]| and ', s)
    return [p.strip().title() for p in parts if p.strip()]


def owners_by_entity(own):
    """Current (not ceased) owners of each entity, and a disclosure type for each entity:
    'individuals' (only individuals), 'companies or other legal entities' (only corporate or legal-person owners),
    'mixed', 'protected' (super-secure owners only), or 'none identified' (statement that no beneficial owner is identified)."""
    cur = own[own.ceased_on.isna()]
    bo = cur[cur.kind.str.contains('beneficial-owner|person-with-significant-control', na=False) & ~cur.kind.str.contains('statement', na=False)]
    st = cur[cur.kind.str.contains('statement', na=False)]
    noid = set(st[st.statement.isin(['no-beneficial-owner-identified'])].company_number)
    def typ(k):
        if 'individual' in k: return 'individual'
        if 'super-secure' in k: return 'protected'
        if 'legal-person' in k: return 'legal'
        return 'corporate'
    bo = bo.assign(t=bo.kind.map(typ))
    g = bo.groupby('company_number').t.agg(lambda x: set(x))
    def disc(oe):
        s = g.get(oe)
        if not s: return 'none identified' if oe in noid else 'no owner data'
        if s == {'individual'}: return 'individuals'
        if s <= {'corporate', 'legal'}: return 'companies or other legal entities'
        if s == {'protected'}: return 'protected'
        return 'mixed'
    return bo, disc


if __name__ == '__main__':
    oc, ent, own = load()
    m = match(oc, ent)
    has = m[[f'has{i}' for i in range(1, 5)]].values; got = m[[f'oe{i}' for i in range(1, 5)]].notna().values
    print('titles', len(oc), 'proprietor slots', has.sum(), 'matched slots', got.sum(), f'{100 * got.sum() / has.sum():.1f}%')
    allm = (got | ~has).all(axis=1); print('titles with every proprietor matched', f'{100 * allm.mean():.1f}%',
                                          'with at least one', f'{100 * got.any(axis=1).mean():.1f}%')
    um = oc.loc[~got[:, 0] & has[:, 0], 'Proprietor Name (1)'].value_counts().head(25); print(um)
