"""Runs the original World3 (Dynamics of Growth in a Finite World, 1974; the Limits to Growth 'standard run')
with PyWorld3 from PyPI, and writes derived/w3_72_standard.csv. Run from src/world3."""
import os, pandas as pd
from pyworld3 import World3
os.makedirs('derived', exist_ok=True)
w = World3(year_max=2100, dt=0.5); w.init_world3_constants(); w.init_world3_variables(); w.set_world3_table_functions()
w.set_world3_delay_functions(); w.run_world3(fast=False)
V = ['pop', 'cbr', 'cdr', 'le', 'io', 'iopc', 'f', 'fpc', 'so', 'sopc', 'ppolx', 'nr', 'nrfr', 'nrur', 'al', 'ly']
df = pd.DataFrame({v: getattr(w, v) for v in V}, index=pd.Index(w.time, name='year')); df = df[df.index == df.index.astype(int)]
df.to_csv('derived/w3_72_standard.csv'); print('1972 pop peak', int(df['pop'].idxmax()), round(df['pop'].max() / 1e9, 2))
