"""Stripboard layout model, checker and SVG renderer.
Strips run horizontally (rows). A hole is (col, row). Cuts sit at holes and split a strip.
Parts: two-or-more-pin parts with pins at holes. Each straight part (pins in one column or one row)
also occupies the holes between its pins ("footprint"), so nothing else may use them.
"""
from collections import defaultdict
import itertools

class Board:
    def __init__(s, W, H):
        s.W, s.H = W, H
        s.cuts = set()
        s.parts = []   # dict(name, kind, pins=[(c,r,net)], value, body)
        s.links = []   # dict(a=(c,r), b=(c,r))
    def cut(s, row, *cols):
        for c in cols: s.cuts.add((c, row))
    def cutcol(s, col, rows):
        for r in rows: s.cuts.add((col, r))
    def part(s, name, kind, pins, value='', **kw):
        s.parts.append(dict(name=name, kind=kind, pins=pins, value=value, **kw))
    def two(s, name, kind, a, b, na, nb, value='', **kw):
        s.part(name, kind, [(a[0], a[1], na), (b[0], b[1], nb)], value, **kw)
    def link(s, a, b):
        s.links.append(dict(a=a, b=b))
    def dip(s, name, value, col, row, n, nets):
        """DIP straddling strips: pins 1..n/2 down column col, pins n..n/2+1 down column col+3."""
        h = n // 2
        pins = []
        for k in range(h):
            pins.append((col, row + k, nets[k + 1]))
        for k in range(h):
            pins.append((col + 3, row + k, nets[n - k]))
        s.part(name, 'dip', pins, value, n=n, col=col, row=row)
        s.cutcol(col + 1, range(row, row + h))

    # ---------- checking ----------
    def pieces(s):
        piece = {}
        pid = 0
        for r in range(s.H):
            cur = None
            for c in range(s.W):
                if (c, r) in s.cuts:
                    cur = None; continue
                if cur is None:
                    pid += 1; cur = pid
                piece[(c, r)] = cur
        return piece

    def footprint(s, a, b):
        (c1, r1), (c2, r2) = a, b
        if c1 == c2:
            return [(c1, r) for r in range(min(r1, r2), max(r1, r2) + 1)]
        if r1 == r2:
            return [(c, r1) for c in range(min(c1, c2), max(c1, c2) + 1)]
        return [a, b]

    def check(s, netlist=None, verbose=True):
        errs = []
        piece = s.pieces()
        use = defaultdict(list)
        # occupancy: pins and link ends are "solder" holes; footprints are "covered" holes
        solder = defaultdict(list); cover = defaultdict(list)
        for p in s.parts:
            for (c, r, n) in p['pins']:
                solder[(c, r)].append(p['name'])
            if p['kind'] == 'dip':
                for k in range(p['n']//2):
                    for dc in (1, 2):
                        cover[(p['col']+dc, p['row']+k)].append(p['name'])
            if p['kind'] != 'dip' and len(p['pins']) == 2:
                a = p['pins'][0][:2]; b = p['pins'][1][:2]
                for h in s.footprint(a, b)[1:-1]:
                    cover[h].append(p['name'])
        for i, l in enumerate(s.links):
            nm = f"link{i}:{l['a']}-{l['b']}"
            solder[l['a']].append(nm); solder[l['b']].append(nm)
            for h in s.footprint(l['a'], l['b'])[1:-1]:
                cover[h].append(nm)
        for h, who in solder.items():
            if not (0 <= h[0] < s.W and 0 <= h[1] < s.H): errs.append(f"off board {h} {who}")
            if h in s.cuts: errs.append(f"solder in cut hole {h}: {who}")
            if len(who) > 1: errs.append(f"hole {h} used twice: {who}")
            if h in cover: errs.append(f"hole {h} soldered by {who} but covered by {cover[h]}")
        for h, who in cover.items():
            if len(who) > 1:
                # two straight parts overlapping the same hole: only an error if they are collinear in the same column/row
                errs.append(f"hole {h} covered by {who}")
        # union-find over pieces
        parent = {}
        def f(x):
            parent.setdefault(x, x)
            while parent[x] != x:
                parent[x] = parent[parent[x]]; x = parent[x]
            return x
        def u(a, b): parent[f(a)] = f(b)
        for l in s.links:
            if l['a'] in piece and l['b'] in piece:
                u(piece[l['a']], piece[l['b']])
        group_nets = defaultdict(set); net_groups = defaultdict(set)
        for p in s.parts:
            for (c, r, n) in p['pins']:
                if (c, r) not in piece: continue
                g = f(piece[(c, r)])
                if n != 'NC':
                    group_nets[g].add(n); net_groups[n].add(g)
                else:
                    group_nets[g].add(f"NC:{p['name']}:{c},{r}")
        for g, ns in group_nets.items():
            if len(ns) > 1: errs.append(f"short: {sorted(ns)}")
        for n, gs in net_groups.items():
            if len(gs) > 1: errs.append(f"open: net {n} split into {len(gs)} groups")
        # netlist comparison: every (part, pin-net) pair as specified must match
        if netlist:
            have = defaultdict(set)
            for p in s.parts:
                have[p['name']] = sorted(n for (_, _, n) in p['pins'])
            for name, nets in netlist.items():
                if name not in have: errs.append(f"missing part {name}")
                elif sorted(nets) != have[name]: errs.append(f"{name}: nets {have[name]} != schematic {sorted(nets)}")
            for name in have:
                if name not in netlist: errs.append(f"extra part {name}")
        if verbose:
            print(f"{len(s.parts)} parts, {len(s.links)} links, {len(s.cuts)} cuts; {len(errs)} problems")
            for e in errs: print("  ", e)
        return errs
