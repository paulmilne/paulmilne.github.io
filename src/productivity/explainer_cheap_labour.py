# Explainer: where the UK's cheap labour came from. One figure, numbers to explainer_cheap_labour_results.json.
# Inputs: ONS KAB9 (average weekly earnings, total pay), L522 (CPIH), LZVB (output per hour), PRDY whole-economy hours
# (data/ons_oph_industry.xlsx, Table_3), Penn World Table 11.0 (rkna, emp, avh).
import csv, json, os, numpy as np, pandas as pd
from style import *
P = '../../explainers/cheap-labour/'; os.makedirs(P, exist_ok=True)
def ons(f):
    rows = list(csv.reader(open(f)))
    return pd.Series({int(r[0]): float(r[1]) for r in rows if len(r) == 2 and r[0].isdigit() and r[1]})
awe, cpih, lz = ons('data/ons_kab9.csv'), ons('data/ons_l522.csv'), ons('data/ons_lzvb.csv')
real = (awe / cpih).dropna()
t3 = pd.read_excel('data/ons_oph_industry.xlsx', sheet_name='Table_3', header=None)
hrs = pd.Series({int(r[0]): float(r[1]) for r in t3.values if str(r[0]).strip().isdigit()})
pwt = pd.read_excel('data/pwt110.xlsx', sheet_name='Data'); u = pwt[pwt.countrycode == 'GBR'].set_index('year')
kph = u.rkna / (u.emp * u.avh)
R = {'real_pay_2008_2014_pct': round(100 * (real[2014] / real[2008] - 1), 1), 'real_pay_2008_2025_pct': round(100 * (real[2025] / real[2008] - 1), 1),
     'real_pay_trough_year': int(real.loc[2008:2020].idxmin()), 'oph_2008_2025_pct': round(100 * (lz[2025] / lz[2008] - 1), 1),
     'ons_hours_2008_2019_pct': round(100 * (hrs[2019] / hrs[2008] - 1), 1), 'pwt_hours_2008_2019_pct': round(100 * ((u.emp * u.avh)[2019] / (u.emp * u.avh)[2008] - 1), 1),
     'kph_growth_1997_2007': round(100 * ((kph[2007] / kph[1997]) ** .1 - 1), 2), 'kph_growth_2007_2019': round(100 * ((kph[2019] / kph[2007]) ** (1 / 12) - 1), 2),
     'awe_release': '17-11-2026', 'cpih_release': '18-11-2026'}
fig, axs = plt.subplots(1, 2, figsize=(11.5, 4.3))
yy = np.arange(2000, 2026)
axs[0].plot(yy, 100 * real[yy] / real[2008], color=C2, lw=2, label='real average weekly pay (AWE ÷ CPIH)')
axs[0].plot(yy, 100 * lz[yy] / lz[2008], color='k', lw=1.6, label='output per hour (LZVB)')
axs[0].axhline(100, color=GR, lw=.6); axs[0].axvspan(2008, 2014, color=GR, alpha=.12, lw=0)
axs[0].set_ylabel('2008 = 100'); axs[0].legend(fontsize=8, loc='upper left'); axs[0].set_title('Pay fell in real terms from 2008 to 2014', fontsize=9.5)
yh = np.arange(1997, 2024)
H = u.emp * u.avh
axs[1].plot(yh, 100 * H[yh] / H[2008], color=C1, lw=2, label='total hours worked')
axs[1].plot(yh, 100 * kph[yh] / kph[2008], color=RD, lw=2, label='capital services per hour')
axs[1].axhline(100, color=GR, lw=.6); axs[1].set_ylabel('2008 = 100'); axs[1].legend(fontsize=8, loc='upper left')
axs[1].set_title('Hours kept rising; capital per hour slowed (Penn World Table)', fontsize=9.5)
fig.tight_layout(); fig.savefig(P + 'fig_cheap_labour.png'); plt.close(fig)
json.dump(R, open('explainer_cheap_labour_results.json', 'w'), indent=1); print(R)
