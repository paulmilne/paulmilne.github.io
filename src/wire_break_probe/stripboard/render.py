import os
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, '../../../electronics/wire-break-probe-2'))
import math, html
from layout import main_board, pen_board
P = 22          # hole pitch in px (0.1 inch)
M = 46          # margin
COL = dict(res='#e9d3a6', cap='#7fb3e0', ecap='#3b5d8c', diode='#2b2b2b', ind='#5c8f5c', xtal='#c9c9c9',
           to92='#333333', dip='#2f2f2f', trim='#4a6fb5', pad='#d9822b')
def xy(c, r, ox, oy): return ox + M + c*P, oy + M + r*P


def legend(o, x0, y0, cols=5, colw=235):
    """Key to the stripboard drawing."""
    items = []
    def it(label, draw): items.append((label, draw))
    it('Copper strip and hole', lambda x, y: f'<rect x="{x-14}" y="{y-7}" width="28" height="14" fill="#d9a066" opacity="0.55"/><circle cx="{x}" cy="{y}" r="2.6" fill="#6b5233"/>')
    it('Track cut at a hole', lambda x, y: f'<rect x="{x-14}" y="{y-7}" width="28" height="14" fill="#d9a066" opacity="0.55"/><rect x="{x-8}" y="{y-7}" width="16" height="14" fill="#efe4c8"/><path d="M{x-5},{y-5}L{x+5},{y+5}M{x-5},{y+5}L{x+5},{y-5}" stroke="#c0392b" stroke-width="2"/>')
    it('Insulated wire link', lambda x, y: f'<line x1="{x-14}" y1="{y}" x2="{x+14}" y2="{y}" stroke="#555" stroke-width="3.2"/><line x1="{x-14}" y1="{y}" x2="{x+14}" y2="{y}" stroke="#9fd0ff" stroke-width="1.6"/><circle cx="{x-14}" cy="{y}" r="3.6" fill="#555"/><circle cx="{x+14}" cy="{y}" r="3.6" fill="#555"/>')
    it('Flying lead to the case', lambda x, y: f'<rect x="{x-5}" y="{y-5}" width="10" height="10" fill="#d9822b" stroke="#7a4a12"/>')
    it('Lead soldered to a hole', lambda x, y: f'<circle cx="{x}" cy="{y}" r="2.6" fill="#999"/><line x1="{x}" y1="{y}" x2="{x+14}" y2="{y}" stroke="#8c8c8c" stroke-width="1.6"/>')
    it('Resistor', lambda x, y: f'<line x1="{x-16}" y1="{y}" x2="{x+16}" y2="{y}" stroke="#8c8c8c" stroke-width="1.6"/><rect x="{x-11}" y="{y-4.5}" width="22" height="9" rx="4" fill="#e9d3a6" stroke="#7d6a45" stroke-width="0.8"/>')
    it('Ceramic or film capacitor', lambda x, y: f'<line x1="{x-16}" y1="{y}" x2="{x+16}" y2="{y}" stroke="#8c8c8c" stroke-width="1.6"/><rect x="{x-7}" y="{y-6}" width="14" height="12" rx="5" fill="#7fb3e0" stroke="#3d6f99" stroke-width="0.8"/>')
    it('Electrolytic capacitor (C3)', lambda x, y: f'<circle cx="{x}" cy="{y}" r="10" fill="#3b5d8c"/>')
    it('Diode, band = cathode', lambda x, y: f'<line x1="{x-16}" y1="{y}" x2="{x+16}" y2="{y}" stroke="#8c8c8c" stroke-width="1.6"/><rect x="{x-11}" y="{y-4}" width="22" height="8" rx="2" fill="#333"/><rect x="{x+6}" y="{y-4}" width="3" height="8" fill="#ddd"/>')
    it('Radial inductor (L1, L2)', lambda x, y: f'<circle cx="{x}" cy="{y}" r="10" fill="#5c8f5c"/>')
    it('Ceramic resonator (X1)', lambda x, y: f'<rect x="{x-14}" y="{y-7}" width="28" height="14" rx="3" fill="#c9c9c9" stroke="#666" stroke-width="0.8"/>')
    it('TO-92, flat face to the right', lambda x, y: f'<path d="M{x-2},{y-12} A10,13 0 0,1 {x-2},{y+12} Z" fill="#333"/>')
    it('DIP IC: notch and dot at pin 1', lambda x, y: f'<rect x="{x-14}" y="{y-10}" width="28" height="20" rx="2" fill="#2f2f2f"/><path d="M{x-4},{y-10} a4,4 0 0,0 8,0" fill="#efe4c8"/><circle cx="{x-9}" cy="{y-5}" r="2" fill="#ddd"/>')
    it('Trimmer potentiometer (VR2)', lambda x, y: f'<rect x="{x-11}" y="{y-11}" width="22" height="22" rx="2" fill="#4a6fb5"/><circle cx="{x}" cy="{y}" r="6" fill="#dfe7f5"/>')
    it('Part standing on end, 0.1 in', lambda x, y: f'<circle cx="{x}" cy="{y}" r="9" fill="#e9d3a6" stroke="#444" stroke-width="0.8"/>')
    for i, (label, draw) in enumerate(items):
        cx = x0 + (i % cols) * colw + 18; cy = y0 + (i // cols) * 30
        o.append(draw(cx, cy))
        o.append(f'<text x="{cx+24}" y="{cy+4}" font-size="11" fill="#333">{html.escape(label)}</text>')
    return y0 + ((len(items) + cols - 1) // cols) * 30

def render(b, title, rownames=None, regions=None, extra_h=0, notes=None, key=False, keycols=5):
    W = 2*M + (b.W-1)*P + 150
    H = 2*M + (b.H-1)*P + 40 + extra_h
    o = []
    o.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Helvetica, Arial, sans-serif">')
    o.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="white"/>')
    bx0, by0 = M - P*0.6, M - P*0.6
    o.append(f'<rect x="{bx0}" y="{by0}" width="{(b.W-1)*P+1.2*P}" height="{(b.H-1)*P+1.2*P}" rx="4" fill="#efe4c8" stroke="#b9a57a"/>')
    # strips
    for r in range(b.H):
        x0, y = xy(0, r, 0, 0)
        o.append(f'<rect x="{x0-P*0.45}" y="{y-P*0.36}" width="{(b.W-1)*P+0.9*P}" height="{P*0.72}" fill="#d9a066" opacity="0.55"/>')
    # cuts: draw as a white gap with a red cross
    for (c, r) in sorted(b.cuts):
        x, y = xy(c, r, 0, 0)
        o.append(f'<rect x="{x-P*0.42}" y="{y-P*0.38}" width="{P*0.84}" height="{P*0.76}" fill="#efe4c8"/>')
        d = P*0.28
        o.append(f'<path d="M{x-d},{y-d}L{x+d},{y+d}M{x-d},{y+d}L{x+d},{y-d}" stroke="#c0392b" stroke-width="2"/>')
    # holes
    for r in range(b.H):
        for c in range(b.W):
            if (c, r) in b.cuts: continue
            x, y = xy(c, r, 0, 0)
            o.append(f'<circle cx="{x}" cy="{y}" r="2.6" fill="#6b5233"/>')
    # column ticks
    for c in range(0, b.W, 5):
        x, y = xy(c, 0, 0, 0)
        o.append(f'<text x="{x}" y="{M-P*0.9}" font-size="9" text-anchor="middle" fill="#7a6a4a">{c}</text>')
    for r in range(b.H):
        x, y = xy(0, r, 0, 0)
        o.append(f'<text x="{M-P*0.9}" y="{y+3}" font-size="9" text-anchor="end" fill="#7a6a4a">{r}</text>')
        if rownames and r in rownames:
            xe, _ = xy(b.W-1, r, 0, 0)
            o.append(f'<text x="{xe+P*0.8}" y="{y+3.5}" font-size="10" fill="#444">{html.escape(rownames[r])}</text>')
    if regions:
        for (c0, c1, name) in regions:
            xa, _ = xy(c0, 0, 0, 0); xb, _ = xy(c1, 0, 0, 0)
            yb = M + (b.H-1)*P + P*1.5
            o.append(f'<path d="M{xa-P*0.4},{yb-6}V{yb}H{xb+P*0.4}V{yb-6}" fill="none" stroke="#888"/>')
            o.append(f'<text x="{(xa+xb)/2}" y="{yb+14}" font-size="11" text-anchor="middle" fill="#555">{html.escape(name)}</text>')
    # links
    for l in b.links:
        (x1, y1), (x2, y2) = xy(*l['a'], 0, 0), xy(*l['b'], 0, 0)
        o.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#555" stroke-width="3.2" stroke-linecap="round"/>')
        o.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#9fd0ff" stroke-width="1.6" stroke-linecap="round"/>')
        for (x, y) in ((x1, y1), (x2, y2)):
            o.append(f'<circle cx="{x}" cy="{y}" r="3.6" fill="#555"/>')
    # parts
    for p in b.parts:
        k = p['kind']; pins = p['pins']; name = p['name']; val = p['value']
        pts = [xy(c, r, 0, 0) for (c, r, _) in pins]
        lab = name
        if k == 'pad':
            x, y = pts[0]
            o.append(f'<rect x="{x-5}" y="{y-5}" width="10" height="10" fill="{COL[k]}" stroke="#7a4a12"/>')
            o.append(f'<circle cx="{x}" cy="{y}" r="2.4" fill="#6b5233"/>')
            if b.W > 10:
                o.append(f'<text x="{x+7}" y="{y-6}" font-size="8.5" fill="#8a4b0f">{html.escape(val)}</text>')
            continue
        if k == 'dip':
            c, r, n = p['col'], p['row'], p['n']
            x0, y0 = xy(c, r, 0, 0); x1, y1 = xy(c+3, r+n//2-1, 0, 0)
            o.append(f'<rect x="{x0+4}" y="{y0-P*0.45}" width="{x1-x0-8}" height="{y1-y0+P*0.9}" rx="2" fill="{COL[k]}"/>')
            o.append(f'<path d="M{(x0+x1)/2-5},{y0-P*0.45} a5,5 0 0,0 10,0" fill="#efe4c8"/>')
            o.append(f'<circle cx="{x0+9}" cy="{y0}" r="2.2" fill="#ddd"/>')
            o.append(f'<text transform="translate({(x0+x1)/2+9},{(y0+y1)/2}) rotate(90)" font-size="9.5" fill="white" text-anchor="middle">{html.escape(name+" "+val)}</text>')
            for (x, y) in pts:
                o.append(f'<rect x="{x-3.5}" y="{y-3}" width="7" height="6" fill="#bbb"/>')
            continue
        if k in ('to92', 'trim'):
            xs = [x for x, _ in pts]; ys = [y for _, y in pts]
            xc, yc = sum(xs)/len(xs), sum(ys)/len(ys)
            if k == 'to92':
                o.append(f'<path d="M{xc+2},{min(ys)-P*0.55} A{P*0.75},{P*1.55} 0 0,1 {xc+2},{max(ys)+P*0.55} Z" fill="{COL[k]}"/>')
                for (x, y), nm in zip(pts, p.get('pinnames', '').split()):
                    o.append(f'<text x="{x+6}" y="{y+3}" font-size="7.5" fill="white">{nm}</text>')
                o.append(f'<text x="{xc+P*0.95}" y="{yc+3}" font-size="9" fill="#222">{html.escape(lab)}</text>')
            else:
                o.append(f'<rect x="{xc-P*0.55}" y="{min(ys)-P*0.5}" width="{P*1.1}" height="{max(ys)-min(ys)+P}" rx="2" fill="{COL[k]}"/>')
                o.append(f'<circle cx="{xc}" cy="{yc}" r="{P*0.32}" fill="#dfe7f5"/>')
                o.append(f'<text x="{xc+P*0.7}" y="{yc+3}" font-size="9" fill="#222">{html.escape(lab)}</text>')
            for (x, y) in pts:
                o.append(f'<circle cx="{x}" cy="{y}" r="2.6" fill="#999"/>')
            continue
        (x1, y1), (x2, y2) = pts
        L = math.hypot(x2-x1, y2-y1); ang = math.degrees(math.atan2(y2-y1, x2-x1))
        o.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#8c8c8c" stroke-width="1.6"/>')
        xc, yc = (x1+x2)/2, (y1+y2)/2
        g = f'<g transform="translate({xc},{yc}) rotate({ang})">'
        if L < P*1.5:      # standing part: draw a circle at the first pin
            o.append(f'<circle cx="{x1}" cy="{y1}" r="{P*0.42}" fill="{COL[k]}" stroke="#444" stroke-width="0.8"/>')
            if k == 'diode':
                o.append(f'<circle cx="{x1}" cy="{y1}" r="{P*0.42}" fill="none" stroke="#ccc" stroke-width="1.5" stroke-dasharray="3,30"/>')
        else:
            bl = min(L-8, P*2.6)
            if k == 'res':
                o.append(g + f'<rect x="{-bl/2}" y="-4.5" width="{bl}" height="9" rx="4" fill="{COL[k]}" stroke="#7d6a45" stroke-width="0.8"/></g>')
            elif k == 'cap':
                o.append(g + f'<rect x="{-min(bl,14)/2}" y="-6" width="{min(bl,14)}" height="12" rx="5" fill="{COL[k]}" stroke="#3d6f99" stroke-width="0.8"/></g>')
            elif k == 'ecap':
                o.append(f'<circle cx="{xc}" cy="{yc}" r="{P*0.75}" fill="{COL[k]}" stroke="#223" stroke-width="0.8"/>')
            elif k == 'diode':
                o.append(g + f'<rect x="{-bl/2}" y="-4" width="{bl}" height="8" rx="2" fill="#333"/><rect x="{bl/2-5}" y="-4" width="3" height="8" fill="#ddd"/></g>')
            elif k == 'ind':
                o.append(f'<circle cx="{xc}" cy="{yc}" r="{P*0.8}" fill="{COL[k]}" stroke="#2f4f2f" stroke-width="0.8"/>')
            elif k == 'xtal':
                o.append(g + f'<rect x="{-bl/2-2}" y="-7" width="{bl+4}" height="14" rx="3" fill="{COL[k]}" stroke="#666" stroke-width="0.8"/></g>')
        for (x, y) in pts:
            o.append(f'<circle cx="{x}" cy="{y}" r="2.6" fill="#999"/>')
        # label beside the body
        if abs(x2-x1) < 1:   # vertical
            o.append(f'<text transform="translate({xc-5},{yc}) rotate(-90)" font-size="8.5" text-anchor="middle" fill="#222">{html.escape(lab)}</text>')
        else:
            o.append(f'<text x="{xc}" y="{yc-9}" font-size="8.5" text-anchor="middle" fill="#222">{html.escape(lab)}</text>')
    # cuts hidden under part bodies (DIP centre columns, horizontal parts straddling a cut): draw them again on top
    hidden = set()
    for p in b.parts:
        if p['kind'] == 'dip':
            for k2 in range(p['n']//2): hidden.add((p['col']+1, p['row']+k2))
        elif len(p['pins']) == 2:
            for h in b.footprint(p['pins'][0][:2], p['pins'][1][:2])[1:-1]:
                if h in b.cuts: hidden.add(h)
    for (c, r) in sorted(hidden):
        x, y = xy(c, r, 0, 0); d = P*0.24
        o.append(f'<path d="M{x-d},{y-d}L{x+d},{y+d}M{x-d},{y+d}L{x+d},{y-d}" stroke="white" stroke-width="3.6"/>')
        o.append(f'<path d="M{x-d},{y-d}L{x+d},{y+d}M{x-d},{y+d}L{x+d},{y-d}" stroke="#e0301e" stroke-width="2"/>')
    yt = M + (b.H-1)*P + (60 if regions else 30)
    if notes:
        for i, t in enumerate(notes):
            o.append(f'<text x="{M-P*0.6}" y="{yt + 14*i}" font-size="10.5" fill="#444">{html.escape(t)}</text>')
        yt += 14*len(notes) + 10
    if key:
        o.append(f'<text x="{M-P*0.6}" y="{yt+6}" font-size="12" font-weight="bold" fill="#333">Key</text>')
        legend(o, M-P*0.6, yt + 28, cols=keycols, colw=(W - 2*M + P) / keycols)
    o.append('</svg>')
    return "\n".join(o)

if __name__ == '__main__':
    rows = {0: '0 V rail', 1: '+5 V rail', 2: '+5 V_R (cols 10–44)', 12: '0 V (cols 0–44)', 13: '0 V (cols 46–69)', 14: 'VCO out bus'}
    regions = [(0, 17, 'supply and 455 kHz injector'), (19, 44, 'two tuned stages and detector'), (46, 69, 'comparator, buffer and VCO')]
    notes = ['Component side, with the copper strips shown through the board. Strips are numbered from the top, holes from the left.']
    open(os.path.join(OUT, 'stripboard_main.svg'), 'w').write(render(main_board(), 'main', rows, regions, extra_h=150, notes=notes, key=True, keycols=5))
    open(os.path.join(OUT, 'stripboard_pen.svg'), 'w').write(render(pen_board(), 'pen', {0: '+5 V_R', 1: 'source', 2: 'gate', 3: '0 V', 4: 'tip'}, None, extra_h=10))
    print('ok')
