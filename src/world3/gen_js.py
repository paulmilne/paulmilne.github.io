"""Generates a JavaScript World3-03 engine from PyWorld3-03 by translating each update equation's Python syntax tree.
Writes world3_engine.js (no dependencies). The call order and argument pattern of each pass are taken from an
instrumented Python run. Run from src/world3."""
import sys, glob, ast, inspect, json, textwrap, numpy as np
sys.path.insert(0, glob.glob('data/PyWorld3-03-*')[0])
from pyworld3 import World3
from pyworld3.specials import Smooth, Dlinf3
from scipy.interpolate import interp1d
NEVER = 4000
w = World3(dt=0.5, year_max=1903, pyear=NEVER, pyear_res_tech=NEVER, pyear_pp_tech=NEVER, pyear_fcaor=NEVER, pyear_y_tech=NEVER)
w.init_world3_constants(); w.init_world3_variables(); w.set_world3_table_functions(); w.set_world3_delay_functions()
n = w.n
arrays = sorted(a for a, v in vars(w).items() if isinstance(v, np.ndarray) and v.shape == (n,))
consts0 = {a: float(v) for a, v in vars(w).items() if isinstance(v, (int, float, np.floating, np.integer)) and not isinstance(v, bool)
          and a not in ('n', 'redo_loop', 'length')}
consts = dict(consts0, year_max=2100.0)
tables = {a[:-2]: {'x': [float(x) for x in v.x], 'y': [float(y) for y in v.y]} for a, v in vars(w).items() if isinstance(v, interp1d)}
delays = {}
for a, v in vars(w).items():
    if isinstance(v, (Smooth, Dlinf3)):
        src = [nm for nm in arrays if getattr(w, nm) is v.in_arr]; assert len(src) == 1, a
        delays[a] = {'type': 'smooth' if isinstance(v, Smooth) and not isinstance(v, Dlinf3) else 'dlinf3', 'input': src[0]}
# --- record one pass of loop0 and of loopk (k = 1) with argument patterns
log = []
for name in [m for m in dir(w) if m.startswith('_update_')]:
    f = getattr(w, name)
    def wrap(*a, _f=f, _n=name):
        log.append((_n, a)); return _f(*a)
    setattr(w, name, wrap)
w.run_world3(fast=False)
def one_pass(calls):
    first = calls[0][0]; out = [calls[0]]
    for nm, a in calls[1:]:
        if nm == first: break
        out.append((nm, a))
    return out
pass0 = one_pass([(nm, a) for nm, a in log if a[0] == 0])
pass1 = one_pass([(nm, a) for nm, a in log if a[0] == 1])
def argpat(a, k):
    return ['k' if v == k else 'km1' for v in a]
order0 = [(nm, argpat(a, 0)) for nm, a in pass0]; order1 = [(nm, argpat(a, 1)) for nm, a in pass1]
print('pass lengths', len(order0), len(order1), 'unique', len(set(x[0] for x in order0)), len(set(x[0] for x in order1)))
# --- translate the update functions
OPS = {ast.Add: '+', ast.Sub: '-', ast.Mult: '*', ast.Div: '/', ast.Lt: '<', ast.Gt: '>', ast.LtE: '<=', ast.GtE: '>=', ast.Eq: '===', ast.NotEq: '!=='}
class JS:
    def __init__(self, params): self.params = set(params); self.locals = set()
    def e(self, x):
        t = type(x)
        if t is ast.Constant:
            if isinstance(x.value, bool): return 'true' if x.value else 'false'
            return (str(x.value) if isinstance(x.value, int) else repr(float(x.value))) if isinstance(x.value, (int, float)) else (_ for _ in ()).throw(ValueError(x.value))
        if t is ast.Name:
            if x.id in self.params or x.id in self.locals: return x.id
            raise ValueError('name ' + x.id)
        if t is ast.Attribute and isinstance(x.value, ast.Name) and x.value.id == 'self':
            a = x.attr
            if a in arrays: return f'V.{a}'
            if a in consts: return f'P.{a}'
            raise ValueError('attr ' + a)
        if t is ast.Subscript:
            return f'{self.e(x.value)}[{self.e(x.slice)}]'
        if t is ast.BinOp:
            if isinstance(x.op, ast.Pow): return f'Math.pow({self.e(x.left)}, {self.e(x.right)})'
            return f'({self.e(x.left)} {OPS[type(x.op)]} {self.e(x.right)})'
        if t is ast.UnaryOp:
            op = {ast.USub: '-', ast.UAdd: '+', ast.Not: '!'}[type(x.op)]; return f'({op}{self.e(x.operand)})'
        if t is ast.Compare:
            assert len(x.ops) == 1; return f'({self.e(x.left)} {OPS[type(x.ops[0])]} {self.e(x.comparators[0])})'
        if t is ast.BoolOp:
            op = ' && ' if isinstance(x.op, ast.And) else ' || '; return '(' + op.join(self.e(v) for v in x.values) + ')'
        if t is ast.IfExp:
            return f'({self.e(x.test)} ? {self.e(x.body)} : {self.e(x.orelse)})'
        if t is ast.Call:
            args = ', '.join(self.e(a) for a in x.args); f = x.func
            if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) and f.value.id == 'self':
                if f.attr.endswith('_f') and f.attr[:-2] in tables: return f'T.{f.attr[:-2]}({args})'
                if f.attr in delays: return f'D.{f.attr}.call({args})'
                raise ValueError('method ' + f.attr)
            if isinstance(f, ast.Name):
                m = {'clip': 'clip', 'switch': 'sw', 'log': 'Math.log', 'exp': 'Math.exp'}
                if f.id in m: return f'{m[f.id]}({args})'
            if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) and f.value.id in ('np', 'math'):
                m = {'maximum': 'Math.max', 'minimum': 'Math.min', 'log': 'Math.log', 'exp': 'Math.exp'}
                if f.attr in m: return f'{m[f.attr]}({args})'
            raise ValueError('call ' + ast.dump(f))
        raise ValueError('expr ' + ast.dump(x))
    def s(self, st, ind):
        p = '  ' * ind; t = type(st)
        if t is ast.Expr and isinstance(st.value, ast.Constant) and isinstance(st.value.value, str): return ''
        if t is ast.Pass: return ''
        if t is ast.Assign:
            assert len(st.targets) == 1; tg = st.targets[0]
            if isinstance(tg, ast.Name):
                decl = '' if tg.id in self.locals else 'let '; self.locals.add(tg.id)
                return f'{p}{decl}{tg.id} = {self.e(st.value)};\n'
            return f'{p}{self.e(tg)} = {self.e(st.value)};\n'
        if t is ast.AugAssign:
            return f'{p}{self.e(st.target)} {OPS[type(st.op)]}= {self.e(st.value)};\n'
        if t is ast.If:
            out = f'{p}if ({self.e(st.test)}) {{\n' + ''.join(self.s(b, ind + 1) for b in st.body) + f'{p}}}'
            if st.orelse: out += ' else {\n' + ''.join(self.s(b, ind + 1) for b in st.orelse) + f'{p}}}'
            return out + '\n'
        raise ValueError('stmt ' + ast.dump(st))
funcs = []
for name in sorted(m for m in dir(type(w)) if m.startswith('_update_')):
    f = getattr(type(w), name); f = getattr(f, '__wrapped__', f)
    tree = ast.parse(textwrap.dedent(inspect.getsource(f))).body[0]
    params = [a.arg for a in tree.args.args][1:]
    js = JS(params); body = ''.join(js.s(st, 2) for st in tree.body)
    funcs.append(f'    {name}({", ".join(params)}) {{\n{body}    }},')
seq0 = []
for sec in ['population', 'capital', 'agriculture', 'pollution', 'resource']:
    f = getattr(type(w), 'loop0_' + sec); tree = ast.parse(textwrap.dedent(inspect.getsource(f))).body[0]
    js = JS(['k'])
    for st in tree.body:
        if isinstance(st, ast.Expr) and isinstance(st.value, ast.Call) and isinstance(st.value.func, ast.Attribute) and st.value.func.attr.startswith('_update_'):
            seq0.append(['call', st.value.func.attr, ['k'] * len(st.value.args)])
        elif isinstance(st, ast.Assign):
            code = js.s(st, 0).replace('[0]', '[k]'); seq0.append(['init', code.strip()])
        elif isinstance(st, ast.If) or (isinstance(st, ast.Expr) and isinstance(st.value, ast.Constant)):
            continue
        else:
            raise ValueError(ast.dump(st))
assert [x[1] for x in seq0 if x[0] == 'call'] == [x[0] for x in order0], 'loop0 order differs from the instrumented run'
inits = [x[1] for x in seq0 if x[0] == 'init']
order0 = []
ii = 0
for x in seq0:
    if x[0] == 'call': order0.append([x[1], x[2]])
    else: order0.append(['__init%d' % ii, ['k']]); ii += 1
eng = f'''// World3-03 engine, generated by src/world3/gen_js.py from PyWorld3-03 (Schell; after Vanwynsberghe), CeCILL 2.1.
// Equations of Meadows, Randers and Meadows (2004). Do not edit by hand: re-run gen_js.py.
const W3_DEFAULTS = {json.dumps(consts)};
const W3_TABLES = {json.dumps(tables)};
const W3_DELAYS = {json.dumps(delays)};
const W3_ARRAYS = {json.dumps(arrays)};
const W3_ORDER0 = {json.dumps(order0)};
const W3_ORDERK = {json.dumps(order1)};
function w3Table(t) {{
  const xs = t.x, ys = t.y, m = xs.length;
  return function (v) {{
    if (Number.isNaN(v)) return NaN;
    if (v < xs[0]) return ys[0];
    if (v > xs[m - 1]) return ys[m - 1];
    let i = 0; while (i < m && xs[i] < v) i++;          // numpy searchsorted, side='left'
    i = Math.min(Math.max(i, 1), m - 1);
    const lo = i - 1, slope = (ys[i] - ys[lo]) / (xs[i] - xs[lo]);
    return slope * (v - xs[lo]) + ys[lo];
  }};
}}
function clip(f2, f1, t, ts) {{ if (Number.isNaN(f1) || Number.isNaN(f2)) return NaN; return t <= ts ? f1 : f2; }}
function sw(v1, v2, b) {{ if (Number.isNaN(v1) || Number.isNaN(v2)) return NaN; return b ? v2 : v1; }}
function w3Run(overrides = {{}}, opts = {{}}) {{
  const P = Object.assign({{}}, W3_DEFAULTS, overrides);
  const dt = P.dt, y0 = P.year_min, y1 = opts.yearMax || P.year_max;
  const n = Math.round((y1 - y0) / dt) + 1;
  const V = {{}};
  for (const a of W3_ARRAYS) V[a] = new Float64Array(n).fill(NaN);
  for (let i = 0; i < n; i++) V.time[i] = y0 + i * dt;
  const T = {{}}; for (const k in W3_TABLES) T[k] = w3Table(W3_TABLES[k]);
  const D = {{}};
  for (const name in W3_DELAYS) {{
    const spec = W3_DELAYS[name], inp = V[spec.input];
    if (spec.type === 'smooth') {{
      const out = new Float64Array(n);
      D[name] = {{ call(k, delay, init) {{ if (k === 0) out[0] = init; else out[k] = out[k - 1] + (inp[k - 1] - out[k - 1]) * (dt / delay); return out[k]; }} }};
    }} else {{
      const o = [new Float64Array(n), new Float64Array(n), new Float64Array(n)];
      D[name] = {{ call(k, delay) {{
        if (k === 0) {{ o[0][0] = o[1][0] = o[2][0] = inp[0]; }}
        else {{
          const a = o[0][k - 1], b = o[1][k - 1], c = o[2][k - 1], g = dt * 3 / delay;
          o[0][k] = a + (inp[k - 1] - a) * g; o[1][k] = b + (a - b) * g; o[2][k] = c + (b - c) * g;
        }}
        return o[2][k]; }} }};
    }}
  }}
  const U = {{
{chr(10).join(funcs)}
{chr(10).join('    __init%d(k) { %s },' % (i, c) for i, c in enumerate(inits))}
  }};
  const pass = (order, k) => {{ for (const [nm, ap] of order) U[nm](...ap.map(s => s === 'k' ? k : k - 1)); }};
  const done = k => W3_ARRAYS.every(a => !Number.isNaN(V[a][k]));
  for (let it = 0; it < 30; it++) {{ pass(W3_ORDER0, 0); if (done(0)) break; }}
  for (let k = 1; k < n; k++) {{ for (let it = 0; it < 30; it++) {{ pass(W3_ORDERK, k); if (done(k)) break; }} }}
  return V;
}}
if (typeof module !== 'undefined') module.exports = {{ w3Run, W3_DEFAULTS }};
'''
open('world3_engine.js', 'w').write(eng)
print('arrays', len(arrays), 'consts', len(consts), 'tables', len(tables), 'delays', delays, 'order0', len(order0), 'orderk', len(order1))
