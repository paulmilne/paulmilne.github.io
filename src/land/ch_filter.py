"""Extract the Register of Overseas Entities from two Companies House bulk files: the companies with numbers starting
'OE' from the Basic Company Data file, and their registrable beneficial owners from the PSC snapshot. Streams both zips;
writes data/roe_entities.csv and data/roe_owners.jsonl.gz (both small). Run from src/land:
    python3 ch_filter.py data/raw/ch/basic_company_data.zip data/raw/ch/psc_snapshot.zip"""
import sys, csv, io, json, zipfile, gzip
basic, psc = sys.argv[1], sys.argv[2]

with zipfile.ZipFile(basic) as z, open('data/roe_entities.csv', 'w', newline='') as out:
    name = z.namelist()[0]
    r = csv.reader(io.TextIOWrapper(z.open(name), encoding='utf-8', errors='replace'))
    head = [h.strip() for h in next(r)]
    keep = ['CompanyName', 'CompanyNumber', 'CompanyStatus', 'CountryOfOrigin', 'IncorporationDate', 'RegAddress.Country'] + \
           [h for h in head if h.startswith('PreviousName_') and h.endswith('CompanyName')]
    idx = [head.index(k) for k in keep]
    w = csv.writer(out); w.writerow(keep); n = 0
    for row in r:
        if len(row) > 1 and row[1].strip().startswith('OE'):
            w.writerow([row[i].strip() for i in idx]); n += 1
print('overseas entities:', n)

with zipfile.ZipFile(psc) as z, gzip.open('data/roe_owners.jsonl.gz', 'wt') as out:
    name = z.namelist()[0]; n = 0
    for line in io.TextIOWrapper(z.open(name), encoding='utf-8', errors='replace'):
        if line.startswith('{"company_number":"OE'):
            d = json.loads(line); x = d.get('data', {})
            rec = {'company_number': d['company_number'], 'kind': x.get('kind'), 'nationality': x.get('nationality'),
                   'country_of_residence': x.get('country_of_residence'), 'ceased_on': x.get('ceased_on'),
                   'notified_on': x.get('notified_on'), 'is_sanctioned': x.get('is_sanctioned'),
                   'name': None if 'individual' in str(x.get('kind')) else x.get('name'),   # no names of individuals are kept
                   'natures_of_control': x.get('natures_of_control'),
                   'identification': x.get('identification'), 'principal_office_country': (x.get('principal_office_address') or {}).get('country'),
                   'statement': x.get('statement')}
            out.write(json.dumps(rec) + '\n'); n += 1
print('owner records:', n)
