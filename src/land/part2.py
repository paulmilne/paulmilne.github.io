"""Part 2: who owns the land. Ownership by area (estimates for England, the largest institutional owners, farm tenure and
woodland), ownership by value (ONS national balance sheet, by sector) and concentration in Scotland.
Writes figures to economics/land-2-ownership/ and part2_results.json."""
from style import *
from common import *
import os
OUTD = OUT + 'land-2-ownership/'; os.makedirs(OUTD, exist_ok=True)
Rz = {}
p1 = json.load(open('part1_results.json'))
ACRE = 0.404686

# ---------------------------------------------------------------- Figure 1: who owns England, by area
# Shrubsole (2019), Who Owns England?, shares of England's land area by type of owner (see the post for sources)
shr = {'Aristocracy and gentry': 30, 'Corporations': 18, 'New money (industrialists, oligarchs, City)': 17,
       'Public sector': 8.5, 'Homeowners': 5, 'Conservation charities': 2, 'Crown and royal family': 1.4,
       'Church of England': 0.5, 'Not accounted for': 17}
# Largest institutional owners (hectares), each from the owner's own latest figure (see the post for sources)
big = {'Ministry of Defence (UK, incl. land held by rights)': 341_300, 'Forestry England (England)': 254_000,
       'National Trust (England, Wales, NI)': 250_000, 'Crown Estate (rural, England, Wales, NI)': 200_000 * ACRE,
       'Duchy of Cornwall': 53_000, 'Church Commissioners': 105_000 * ACRE, 'Duchy of Lancaster': 44_748 * ACRE}
homes = p1['homes_and_gardens_pct'] / 100 * p1['eng_total_ha']   # residential buildings and gardens, England 2022, ha
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.8, 4.6), gridspec_kw={'width_ratios': [1, 1.15]})
ks = list(shr); y = np.arange(len(ks))[::-1]
a1.barh(y, [shr[k] for k in ks], color=[GR if k.startswith('Not') else (C3 if k in ('Public sector', 'Conservation charities') else
                                         (GO if k == 'Homeowners' else C1)) for k in ks])
for yi, k in zip(y, ks): a1.text(shr[k] + .4, yi, f'{shr[k]:g}%', va='center', fontsize=8)
a1.set_yticks(y); a1.set_yticklabels(ks, fontsize=8.5); a1.set_xlim(0, 36); a1.grid(axis='y', visible=False)
a1.set_xlabel("Share of England's land area (%)"); a1.set_title('Who owns England: an estimate', fontsize=10.5, loc='left')
kb = list(big); yb = np.arange(len(kb))[::-1]
a2.barh(yb, [big[k] / 1e3 for k in kb], color=C1)
for yi, k in zip(yb, kb): a2.text(big[k] / 1e3 + 6, yi, f'{big[k] / 1e3:.0f}', va='center', fontsize=8)
a2.axvline(homes / 1e3, color=GO, lw=1.2, ls='--')
a2.text(homes / 1e3 - 8, -0.9, f'All homes and gardens in England: {homes / 1e3:.0f}', color=GO, fontsize=8, ha='right')
a2.set_yticks(yb); a2.set_yticklabels(kb, fontsize=8); a2.set_xlim(0, 900); a2.set_ylim(-1.4, len(kb) - .4)
a2.grid(axis='y', visible=False); a2.set_xlabel('Thousand hectares')
a2.set_title('The largest institutional landowners', fontsize=10.5, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_owners.png'); plt.close()
Rz['shrubsole_named_private_pct'] = shr['Aristocracy and gentry'] + shr['Corporations'] + shr['New money (industrialists, oligarchs, City)']
Rz['homes_gardens_eng_kha'] = int(round(homes / 1e3)); Rz['homes_gardens_eng_pct'] = p1['homes_and_gardens_pct']
Rz['big7_total_kha'] = int(round(sum(big.values()) / 1e3)); Rz['crown_estate_rural_ha'] = int(round(big['Crown Estate (rural, England, Wales, NI)'], -3))
Rz['church_commissioners_ha'] = int(round(big['Church Commissioners'], -3)); Rz['duchy_lancaster_ha'] = int(round(big['Duchy of Lancaster'], -3))
Rz['mod_share_uk_pct'] = round(100 * 341_300 / UK_AREA_HA, 1); Rz['fe_share_eng_pct'] = round(100 * 254_000 / ENG_AREA_HA, 1)

# ---------------------------------------------------------------- Figure 2: who owns land by value (ONS national balance sheet)
rows = sheet('ons_nbs.xlsx', 'data')
T, C = rows[0], rows[1]
col = {c: j for j, c in enumerate(C)}
yrs = [int(r[0]) for r in rows[7:] if str(r[0]).isdigit()]
def ser(cdid):
    j = col[cdid]
    return pd.Series({int(r[0]): num(r[j]) for r in rows[7:] if str(r[0]).isdigit()}).dropna() / 1e6   # £ trillion
sect = {'Households': ser('E44N'), 'Charities and other non-profits': ser('E44O'), 'Private companies': ser('E43J'),
        'Public corporations': ser('E43E'), 'Financial companies': ser('E43K'), 'Central government': ser('E447'),
        'Local government': ser('E44C')}
land = ser('E44R'); nw = ser('CGDA')
df = pd.DataFrame(sect).loc[1995:]
assert (abs(df.sum(axis=1) - land.loc[1995:]) < .01).all()
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.5, 4.3))
cols = [GO, PU, C1, '#7fa6d6', GR, C3, '#8fd1b4']
a1.stackplot(df.index, df.T.values, colors=cols, labels=df.columns)
a1.set_ylabel('£ trillion, current prices'); a1.legend(fontsize=7.5, loc='upper left')
a1.set_title('Value of UK land, by who owns it', fontsize=10.5, loc='left')
sh = 100 * df.div(df.sum(axis=1), axis=0)
a2.plot(sh.index, sh['Households'] + sh['Charities and other non-profits'], color=GO, lw=1.8, label='Households and non-profits')
a2.plot(sh.index, sh['Private companies'] + sh['Financial companies'], color=C1, lw=1.8, label='Private and financial companies')
a2.plot(sh.index, sh['Central government'] + sh['Local government'] + sh['Public corporations'], color=C3, lw=1.8,
        label='Public sector (incl. public corporations)')
a2.plot((100 * land / nw).loc[1995:].index, (100 * land / nw).loc[1995:], color='k', lw=1.2, ls='--', label='Land as a share of UK net worth')
a2.set_ylim(0, 100); a2.set_ylabel('%'); a2.legend(fontsize=7.5, loc='upper right', bbox_to_anchor=(1, .93))
a2.set_title('Shares of the value of UK land', fontsize=10.5, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_value.png'); plt.close()
Y = int(df.index.max()); Rz['nbs_last_year'] = Y
Rz['land_value_tn_last'] = round(land[Y], 2); Rz['land_value_tn_1995'] = round(land[1995], 2)
Rz['land_share_networth_last_pct'] = round(100 * land[Y] / nw[Y]); Rz['land_share_networth_1995_pct'] = round(100 * land[1995] / nw[1995])
Rz['hh_share_last_pct'] = round(sh['Households'][Y]); Rz['hh_share_1995_pct'] = round(sh['Households'][1995])
Rz['hh_npish_share_last_pct'] = round(sh['Households'][Y] + sh['Charities and other non-profits'][Y])
Rz['companies_share_last_pct'] = round(sh['Private companies'][Y] + sh['Financial companies'][Y])
Rz['public_share_last_pct'] = round(sh['Central government'][Y] + sh['Local government'][Y] + sh['Public corporations'][Y], 1)
Rz['public_share_1995_pct'] = round(sh['Central government'][1995] + sh['Local government'][1995] + sh['Public corporations'][1995], 1)
Rz['govt_land_tn_last'] = round(df['Central government'][Y] + df['Local government'][Y], 2)
Rz['hh_land_tn_last'] = round(df['Households'][Y], 2); Rz['companies_land_tn_last'] = round(df['Private companies'][Y], 2)
Rz['land_value_x_1995_last'] = round(land[Y] / land[1995], 1)

# ---------------------------------------------------------------- Figure 3: farm tenure (England) and woodland ownership (UK nations)
tt = sheet('defra_ag_land_ownership_england.ods', 'Tenure_type')
ten = year_rows(tt, 1, 2, 9)
own, rent = ten['Land owned'], ten['Land rented in for 1 year or more']
fat, fbt = ten['Full Agricultural Tenancies'], ten['Farm Business Tenancies']
wood = {}
for s, nm in [('Table_1', 'England'), ('Table_2', 'Wales'), ('Table_3', 'Scotland'), ('Table_4', 'Northern Ireland')]:
    r_ = sheet('fr_woodland_area_2026.ods', s)[-1]
    wood[nm] = {'Public': num(r_[2]) + num(r_[4]), 'Private': num(r_[1]) + num(r_[3])}
wood = pd.DataFrame(wood).T
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.5, 4.2))
a1.plot(own.index, own / 1e6, color=C1, lw=1.8, label='Owned by the farmer')
a1.plot(rent.index, rent / 1e6, color=C2, lw=1.8, label='Rented for a year or more')
a1.plot(fat.index, fat / 1e6, color=C2, lw=1.1, ls='--', label='  of which: lifetime tenancies (1986 Act)')
a1.plot(fbt.index, fbt / 1e6, color=C2, lw=1.1, ls=':', label='  of which: farm business tenancies (1995 Act)')
a1.set_ylim(0, 7); a1.set_ylabel('Million hectares'); a1.legend(fontsize=7.5, loc='center', bbox_to_anchor=(.55, .63))
a1.set_title('Farmland by tenure, England', fontsize=10.5, loc='left')
x = np.arange(len(wood))
a2.bar(x, wood.Private / 1e3, color=GO, label='Private')
a2.bar(x, wood.Public / 1e3, bottom=wood.Private / 1e3, color=C3, label='Public')
for xi, (nm, r_) in zip(x, wood.iterrows()):
    a2.text(xi, (r_.Private + r_.Public) / 1e3 + .03, f'{100 * r_.Public / (r_.Public + r_.Private):.0f}% public', ha='center', fontsize=8)
a2.set_xticks(x); a2.set_xticklabels(wood.index, fontsize=9); a2.set_ylabel('Million hectares'); a2.legend(fontsize=8)
a2.set_title('Woodland by ownership, 2026', fontsize=10.5, loc='left'); a2.grid(axis='x', visible=False)
fig.tight_layout(); fig.savefig(OUTD + 'fig_tenure.png'); plt.close()
Ly = int(own.dropna().index.max())
Rz['ten_year_last'] = Ly; Rz['farm_owned_mha_last'] = round(own[Ly] / 1e6, 2); Rz['farm_rented_mha_last'] = round(rent[Ly] / 1e6, 2)
Rz['farm_rented_share_last_pct'] = round(100 * rent[Ly] / (own[Ly] + rent[Ly]))
Rz['farm_rented_share_2002_pct'] = round(100 * rent[2002] / (own[2002] + rent[2002]))
Rz['fat_mha_2002'] = round(fat[2002] / 1e6, 2); Rz['fat_mha_last'] = round(fat[Ly] / 1e6, 2)
Rz['fbt_mha_2002'] = round(fbt[2002] / 1e6, 2); Rz['fbt_mha_last'] = round(fbt[Ly] / 1e6, 2)
Rz['fat_change_pct'] = round(100 * (fat[Ly] / fat[2002] - 1))
for nm in wood.index:
    Rz[f'wood_public_pct_{nm.lower().replace(" ", "_")}'] = round(100 * wood.Public[nm] / wood.sum(axis=1)[nm])
Rz['wood_public_pct_uk'] = round(100 * wood.Public.sum() / wood.values.sum())

# ---------------------------------------------------------------- Scotland: concentration (SPICe briefing SB 26-66, from Who Owns Scotland)
sc = {2012: (440, 3161), 2024: (421, 2588), 2025: (408, 2413)}
Rz['scot_owners_half_2012'], Rz['scot_owners_70_2012'] = sc[2012]; Rz['scot_owners_half_2025'], Rz['scot_owners_70_2025'] = sc[2025]
Rz['scot_community_ha_2012'] = 172_294; Rz['scot_community_ha_2025'] = 216_485
Rz['scot_community_growth_pct'] = round(100 * (216_485 / 172_294 - 1))
# ---------------------------------------------------------------- Figure 4: what HM Land Registry's company register shows
# Needs data/ccod_slim.csv.gz, made by ccod_slim.py from the CCOD file (free, but needs a sign-in; see get_data.sh)
if os.path.exists('data/ccod_slim.csv.gz'):
    cc = pd.read_csv('data/ccod_slim.csv.gz', dtype={'regno': str, 'name': str}, keep_default_na=False,
                     usecols=['tenure', 'name', 'regno', 'category', 'year', 'land'])
    cc = cc[cc.tenure.isin(['Freehold', 'Leasehold'])]
    cc['year'] = pd.to_numeric(cc.year, errors='coerce')
    def grp(c):
        if c.startswith('Limited Company') or c in ('Limited Liability Partnership', 'Unlimited Company'): return 'Companies and LLPs'
        if c in ('Local Authority', 'County Council'): return 'Councils'
        if any(w in c for w in ('Society', 'Housing Association', 'Provident')): return 'Housing associations and societies'
        return 'Other corporate bodies'
    cc['group'] = cc.category.map(grp)
    cc['key'] = cc.regno.where(cc.regno != '', cc.name)
    size = cc.groupby('key').size()
    ltd = cc.category.str.startswith('Limited Company')
    cc['small'] = ltd & cc.key.map(size).le(10)
    order = ['Companies and LLPs', 'Housing associations and societies', 'Councils', 'Other corporate bodies']
    t = cc.groupby(['group', 'tenure']).size().unstack().reindex(order)
    yr = cc[ltd & cc.year.between(2000, 2025)].groupby(['year', 'small']).size().unstack()
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.5, 4.2), gridspec_kw={'width_ratios': [1, 1.2]})
    yy = np.arange(len(order))[::-1]
    a1.barh(yy, t.Freehold / 1e6, color=C1, label='Freehold'); a1.barh(yy, t.Leasehold / 1e6, left=t.Freehold / 1e6, color='#7fa6d6', label='Leasehold')
    for yi, g in zip(yy, order): a1.text(t.loc[g].sum() / 1e6 + .04, yi, f'{t.loc[g].sum() / 1e6:.2f}m', va='center', fontsize=8)
    a1.set_yticks(yy); a1.set_yticklabels(order, fontsize=8.5); a1.set_xlim(0, 3.8); a1.grid(axis='y', visible=False)
    a1.set_xlabel('Million registered titles'); a1.legend(fontsize=8, loc='lower right')
    a1.set_title('Titles owned by UK companies and\ncorporate bodies, by type, Dec 2026', fontsize=10, loc='left')
    a2.plot(yr.index, yr[True] / 1e3, color=C2, lw=1.8, label='Companies owning 10 titles or fewer')
    a2.plot(yr.index, yr[False] / 1e3, color=C1, lw=1.8, label='Companies owning more than 10')
    a2.axvspan(2017, 2020, color=GR, alpha=.15); a2.text(2017.2, a2.get_ylim()[1] * .93 if False else 150, 'mortgage interest\nrelief restricted\nfor individuals', fontsize=7.5)
    a2.set_ylim(0, 170); a2.set_ylabel('Thousand titles'); a2.legend(fontsize=8, loc='upper left')
    a2.set_title('Titles held by limited companies, by year the\ncurrent owner was registered', fontsize=10, loc='left')
    fig.tight_layout(); fig.savefig(OUTD + 'fig_companies.png'); plt.close()
    Rz['cc_titles_m'] = round(len(cc) / 1e6, 2); Rz['cc_freehold_pct'] = round(100 * (cc.tenure == 'Freehold').mean())
    for g, short in zip(order, ['companies', 'ha', 'councils', 'other']):
        Rz[f'cc_{short}_m'] = round(t.loc[g].sum() / 1e6, 2); Rz[f'cc_{short}_pct'] = round(100 * t.loc[g].sum() / len(cc))
    Rz['cc_land_pct'] = round(100 * cc.land.mean()); Rz['cc_councils_land_pct'] = round(100 * cc[cc.group == 'Councils'].land.mean())
    Rz['cc_ltd_companies_k'] = int(round(size[cc[ltd].key.unique()].size / 1e3))
    sl = size[cc[ltd].key.unique()]
    Rz['cc_ltd_one_title_k'] = int(round((sl == 1).sum() / 1e3)); Rz['cc_ltd_le10_pct'] = round(100 * (sl <= 10).mean())
    Rz['cc_small_titles_k'] = int(round(cc.small.sum() / 1e3))
    Rz['cc_small_added_2010_k'] = int(round(yr[True][2010] / 1e3)); Rz['cc_small_added_2025_k'] = int(round(yr[True][2025] / 1e3))
    Rz['cc_small_share_added_2025_pct'] = round(100 * yr[True][2025] / yr.loc[2025].sum())
    Rz['cc_small_share_added_2010_pct'] = round(100 * yr[True][2010] / yr.loc[2010].sum())
    # largest owners by number of titles, with a broad type
    def kind(name, cat):
        n = name.upper()
        if 'HIGHWAYS' in n: return 'roads'
        if any(w in n for w in ('POWER', 'ELECTRIC', 'POWERGRID')): return 'electricity network'
        if 'TELECOM' in n: return 'telecoms'
        if cat in ('Local Authority', 'County Council') or 'MINISTERS' in n: return 'government'
        if any(w in cat for w in ('Society', 'Housing Association', 'Provident')) or 'HOUSING' in n or 'TRUST' in n: return 'housing association'
        if 'CHURCH' in n: return 'church'
        return 'property company'
    top = cc.groupby('key').agg(n=('name', 'size'), nm=('name', 'first'), ct=('category', 'first')).sort_values('n', ascending=False).head(15)
    Rz['cc_top15'] = [[r['nm'].title(), int(r['n']), kind(r['nm'], r['ct'])] for _, r in top.iterrows()]
# ---------------------------------------------------------------- Figure 5: overseas companies (HM Land Registry OCOD)
oc_files = sorted(f for f in os.listdir(R) if f.upper().startswith('OCOD_FULL'))
if oc_files:
    oc = pd.read_csv(R + oc_files[-1], dtype=str, keep_default_na=False, encoding='latin-1',
                     usecols=['Tenure', 'District', 'Region', 'Country Incorporated (1)'])
    oc = oc[oc.Tenure.isin(['Freehold', 'Leasehold'])]
    ctry = oc['Country Incorporated (1)'].str.strip().str.upper()
    crown = {'JERSEY', 'GUERNSEY', 'ISLE OF MAN'}
    bot = {'BRITISH VIRGIN ISLANDS', 'GIBRALTAR', 'CAYMAN ISLANDS', 'BERMUDA', 'ANGUILLA', 'TURKS AND CAICOS ISLANDS',
           'MONTSERRAT', 'FALKLAND ISLANDS'}
    vc = ctry.value_counts(); top = vc.head(14)[::-1]
    def colr(c): return C2 if c in crown else (GO if c in bot else C1)
    reg = oc.Region.str.title().value_counts()[::-1]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.5, 4.6), gridspec_kw={'width_ratios': [1.1, 1]})
    a1.barh(np.arange(len(top)), top / 1e3, color=[colr(c) for c in top.index])
    for i, v in enumerate(top): a1.text(v / 1e3 + .3, i, f'{v / 1e3:.1f}', va='center', fontsize=7.5)
    a1.set_yticks(np.arange(len(top))); a1.set_yticklabels([c.title().replace(' Of ', ' of ') for c in top.index], fontsize=8); a1.grid(axis='y', visible=False)
    a1.set_xlabel('Thousand titles'); a1.set_xlim(0, 28)
    from matplotlib.patches import Patch
    a1.legend(handles=[Patch(color=C2, label='Crown dependencies'), Patch(color=GO, label='British overseas territories'),
                       Patch(color=C1, label='Other')], fontsize=7.5, loc='lower right')
    a1.set_title('Titles owned by overseas companies,\nby where the company is incorporated', fontsize=10, loc='left')
    a2.barh(np.arange(len(reg)), reg / 1e3, color=C1)
    for i, v in enumerate(reg): a2.text(v / 1e3 + .3, i, f'{v / 1e3:.1f}', va='center', fontsize=7.5)
    a2.set_yticks(np.arange(len(reg))); a2.set_yticklabels(reg.index.str.replace('Yorks And Humber', 'Yorkshire and Humber'), fontsize=8)
    a2.grid(axis='y', visible=False); a2.set_xlabel('Thousand titles'); a2.set_xlim(0, 45)
    a2.set_title('By region of England and Wales', fontsize=10, loc='left')
    fig.tight_layout(); fig.savefig(OUTD + 'fig_overseas.png'); plt.close()
    n = len(oc); Rz['oc_titles'] = n; Rz['oc_countries'] = int(ctry.nunique())
    Rz['oc_crown_pct'] = round(100 * ctry.isin(crown).mean()); Rz['oc_bot_pct'] = round(100 * ctry.isin(bot).mean())
    Rz['oc_crown_bot_pct'] = round(100 * ctry.isin(crown | bot).mean())
    for c in ['JERSEY', 'BRITISH VIRGIN ISLANDS', 'GUERNSEY', 'ISLE OF MAN']: Rz['oc_' + c.lower().replace(' ', '_')] = int(vc[c])
    Rz['oc_london_pct'] = round(100 * (oc.Region == 'GREATER LONDON').mean())
    dv = oc.District.value_counts()
    Rz['oc_westminster'] = int(dv['CITY OF WESTMINSTER']); Rz['oc_kensington'] = int(dv['KENSINGTON AND CHELSEA'])
    Rz['oc_freehold_pct'] = round(100 * (oc.Tenure == 'Freehold').mean())
    # Russia and the Gulf states, by country of incorporation (the UAE's emirates and free zones are recorded separately)
    uae = ctry.str.contains('EMIRATES|DUBAI|ABU DHABI|RAS AL KHAIMAH|SHARJAH|AJMAN|FUJAIRAH|UMM AL', regex=True)
    gulf = {'UAE': int(uae.sum()), 'Saudi Arabia': int((ctry == 'SAUDI ARABIA').sum()), 'Qatar': int((ctry == 'QATAR').sum()),
            'Kuwait': int((ctry == 'KUWAIT').sum()), 'Bahrain': int((ctry == 'BAHRAIN').sum()), 'Oman': int((ctry == 'OMAN').sum())}
    for k, v in gulf.items(): Rz['oc_' + k.lower().replace(' ', '_')] = v
    Rz['oc_gulf_total'] = sum(gulf.values()); Rz['oc_gulf_pct'] = round(100 * sum(gulf.values()) / n, 1)
    Rz['oc_russia'] = int(ctry.isin(['RUSSIA', 'RUSSIAN FEDERATION']).sum())
    if 'cc_titles_m' in Rz: Rz['oc_vs_cc_pct'] = round(100 * n / (Rz['cc_titles_m'] * 1e6), 1)
# ---------------------------------------------------------------- Figure 6: who is behind the overseas companies (Register of Overseas Entities)
# Needs data/roe_entities.csv and data/roe_owners.jsonl.gz, made by ch_filter.py from Companies House bulk files (see get_data.sh)
if oc_files and os.path.exists('data/roe_owners.jsonl.gz'):
    import roe, collections
    ocr, ent, own = roe.load(R)
    mt = roe.match(ocr, ent)
    bo, disc = roe.owners_by_entity(own)
    has = mt[[f'has{i}' for i in range(1, 5)]].values; got = mt[[f'oe{i}' for i in range(1, 5)]].notna().values
    first = mt.oe1
    dtype = first.map(lambda x: disc(x) if isinstance(x, str) else 'not matched')
    labels = {'individuals': 'Named individuals only', 'mixed': 'Individuals and legal entities',
              'companies or other legal entities': 'Companies, funds or governments only',
              'none identified': 'No beneficial owner identified\n(managing officers named instead)',
              'protected': 'Owners protected from disclosure', 'no owner data': 'No owner data', 'not matched': 'Not found on the register'}
    dc = dtype.value_counts()
    ind = bo[bo.t == 'individual'].copy(); ind['nats'] = ind.nationality.map(roe.nationalities)
    byoe = {k: g for k, g in ind.groupby('company_number')}
    w, anyc = collections.Counter(), collections.Counter()
    jur = ocr['Country Incorporated (1)'].str.strip().str.upper()
    brit_w = collections.Counter(); ind_w = collections.Counter()
    for oe, grp in first.dropna().groupby(first.dropna()):
        if oe not in byoe: continue
        g = byoe[oe]; n = len(grp); k = len(g); seen = set()
        for ns in g.nats:
            ns = ns or ['Not stated']
            for x in ns: w[x] += n / k / len(ns); seen.add(x)
        for x in seen: anyc[x] += n
        jj = jur[grp.index].value_counts()
        share_brit = sum(('British' in (ns or [])) for ns in g.nats) / k
        for j_, c_ in jj.items(): brit_w[j_] += c_ * share_brit; ind_w[j_] += c_
    gulf = ['Saudi Arabian', 'Kuwaiti', 'Emirati', 'Qatari', 'Bahraini', 'Omani']
    top = [x for x, _ in w.most_common(16) if x != 'Not stated'][:15][::-1]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.8, 4.8), gridspec_kw={'width_ratios': [1.05, 1]})
    order = ['individuals', 'mixed', 'companies or other legal entities', 'none identified', 'protected', 'not matched']
    yy = np.arange(len(order))[::-1]
    a1.barh(yy, [dc.get(k, 0) / 1e3 for k in order], color=[C1, C1, PU, C2, GR, RD])
    for yi, k in zip(yy, order): a1.text(dc.get(k, 0) / 1e3 + .4, yi, f'{dc.get(k, 0) / 1e3:.1f}', va='center', fontsize=8)
    a1.set_yticks(yy); a1.set_yticklabels([labels[k] for k in order], fontsize=8); a1.grid(axis='y', visible=False)
    a1.set_xlim(0, 42); a1.set_xlabel('Thousand titles')
    a1.set_title('What the register reveals about the owners\nof titles held by overseas companies', fontsize=10, loc='left')
    a2.barh(np.arange(len(top)), [w[x] / 1e3 for x in top],
            color=[C1 if x == 'British' else (GO if x in gulf else (RD if x == 'Russian' else GR)) for x in top])
    for i, x in enumerate(top): a2.text(w[x] / 1e3 * 1.08, i, f'{w[x] / 1e3:.1f}', va='center', fontsize=7.5)
    a2.set_yticks(np.arange(len(top))); a2.set_yticklabels(top, fontsize=8); a2.grid(axis='y', visible=False)
    a2.set_xscale('log'); a2.set_xlim(.3, 40); a2.set_xticks([.5, 1, 2, 5, 10, 20])
    a2.xaxis.set_major_formatter(matplotlib.ticker.FormatStrFormatter('%g')); a2.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    a2.set_xlabel('Thousand titles, log scale (joint owners share a title)')
    a2.set_title('Nationality of the named individual owners', fontsize=10, loc='left')
    fig.tight_layout(); fig.savefig(OUTD + 'fig_roe.png'); plt.close()
    n = len(ocr)
    Rz['roe_entities_active'] = len(ent); Rz['roe_match_slots_pct'] = round(100 * got.sum() / has.sum(), 1)
    Rz['roe_titles_matched_pct'] = round(100 * got.any(axis=1).mean(), 1)
    for k in order + ['no owner data']: Rz['roe_titles_' + k.replace(' ', '_')] = int(dc.get(k, 0))
    Rz['roe_titles_individuals_any'] = int(dc.get('individuals', 0) + dc.get('mixed', 0))
    Rz['roe_titles_not_matched_pct'] = round(100 * dc.get('not matched', 0) / n, 1)
    Rz['roe_titles_none_identified_pct'] = round(100 * dc.get('none identified', 0) / n, 1)
    tw = sum(v for k, v in w.items())
    for x in ['British', 'American', 'Saudi Arabian', 'Irish', 'Chinese', 'Russian'] + gulf:
        Rz['roe_w_' + x.lower().replace(' ', '_')] = int(round(w[x])); Rz['roe_any_' + x.lower().replace(' ', '_')] = int(anyc[x])
    Rz['roe_w_british_share_pct'] = round(100 * w['British'] / tw); Rz['roe_w_total'] = int(round(tw))
    Rz['roe_gulf_w'] = int(round(sum(w[x] for x in gulf))); Rz['roe_gulf_w_share_pct'] = round(100 * sum(w[x] for x in gulf) / tw, 1)
    Rz['roe_russian_w_share_pct'] = round(100 * w['Russian'] / tw, 2)
    for j_ in ['JERSEY', 'BRITISH VIRGIN ISLANDS', 'GUERNSEY', 'ISLE OF MAN']:
        Rz['roe_british_share_' + j_.lower().replace(' ', '_')] = round(100 * brit_w[j_] / ind_w[j_])
    lp = bo[bo.t == 'legal']; tcount = first.value_counts()
    Rz['roe_titles_govt_bo'] = int(first.isin(set(lp.company_number)).sum())
    gv = lp.assign(n=lp.company_number.map(tcount).fillna(0)).groupby('name').n.sum().sort_values(ascending=False)
    Rz['roe_govt_top'] = [[k, int(v)] for k, v in gv.head(10).items()]
    sanc = set(bo[bo.is_sanctioned == True].company_number)
    Rz['roe_sanctioned_entities'] = len(sanc); Rz['roe_sanctioned_titles'] = int(first.isin(sanc).sum())
save('part2_results.json', Rz)
