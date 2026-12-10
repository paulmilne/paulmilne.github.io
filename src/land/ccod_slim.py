"""Reduce HM Land Registry's 'UK companies that own property in England and Wales' file (CCOD, about 1.6 GB) to the
columns this series uses, reading it in chunks. Writes data/ccod_slim.csv.gz. Run from src/land:
    python3 ccod_slim.py data/raw/CCOD_FULL_2026_12.csv"""
import sys, re, pandas as pd
src = sys.argv[1]
cols = {'Tenure': 'tenure', 'District': 'district', 'Region': 'region', 'Price Paid': 'price',
        'Multiple Address Indicator': 'multi', 'Property Address': 'address',
        'Proprietor Name (1)': 'name', 'Company Registration No. (1)': 'regno', 'Proprietorship Category (1)': 'category',
        'Date Proprietor Added': 'added', 'Proprietor Name (2)': 'name2'}
out, n = [], 0
for ch in pd.read_csv(src, usecols=list(cols), dtype=str, chunksize=250_000, keep_default_na=False, encoding='latin-1'):
    ch = ch.rename(columns=cols)
    # 'Land' titles: the description starts with land, not an addressed building (e.g. "Land lying to the south of ...")
    ch['land'] = ch.address.str.match(r'(?i)\s*(land|plot|site|field|the site)\b').astype(int)
    ch['year'] = pd.to_numeric(ch.added.str[-4:], errors='coerce')
    ch['price'] = pd.to_numeric(ch.price, errors='coerce')
    ch['joint'] = (ch.name2.str.len() > 0).astype(int)
    out.append(ch[['tenure', 'district', 'region', 'price', 'multi', 'name', 'regno', 'category', 'year', 'land', 'joint']])
    n += len(ch)
d = pd.concat(out)
d.to_csv('data/ccod_slim.csv.gz', index=False, compression='gzip')
print(n, 'titles;', d.memory_usage(deep=True).sum() / 1e6, 'MB in memory')
