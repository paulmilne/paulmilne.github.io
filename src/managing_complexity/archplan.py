import clingo, json
def solve(extra="", t=2):
    ctl = clingo.Control(['--opt-mode=opt', '--warn=none', '-c', f't={t}']); ctl.load('archplan.lp'); ctl.add('base', [], extra); ctl.ground([('base', [])])
    out = {}
    def on(m): out['cost'] = list(m.cost); out['atoms'] = sorted(str(s) for s in m.symbols(shown=True))
    ctl.solve(on_model=on); return out
R = {}
R['time first, 2 teams'] = solve()
R['cost first, 2 teams'] = solve("#minimize { K@3,C : use(C,V), cost(C,V,K) }.")
R['time first, 3 teams'] = solve(t=3)
R['cost first, 3 teams'] = solve("#minimize { K@3,C : use(C,V), cost(C,V,K) }.", t=3)
for k, v in R.items():
    if v: print(k, v['cost'], [a for a in v['atoms'] if a.startswith('use') or a.startswith('finish')])
json.dump({k: v for k, v in R.items() if v}, open('archplan.json', 'w'), indent=1)
