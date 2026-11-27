# Draws schematic.svg for Part 1: the Sinclair Scientific circuit, redrawn and simplified
# from the kit manual schematic (Datamath Calculator Museum scan) as published by
# Adam Wilson, Retro Repairs and Refurbs (2022). Usage: python3 schematic.py
# Redrawn, simplified schematic of the Sinclair Scientific (SVG)
W, H = 1100, 800
o = []
def ln(x1,y1,x2,y2,c='#222',w=1.4,dash=None): o.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}"' + (f' stroke-dasharray="{dash}"' if dash else '') + '/>')
def pl(pts,c='#222',w=1.4): o.append('<polyline fill="none" stroke="%s" stroke-width="%s" points="%s"/>' % (c,w,' '.join(f'{x},{y}' for x,y in pts)))
def tx(x,y,s,size=11,anchor='start',c='#222',wt='normal',it=False): o.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{c}" font-weight="{wt}"' + (' font-style="italic"' if it else '') + f'>{s}</text>')
def rect(x,y,w,h,f='#fff',s='#222',r=3,sw=1.6): o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}" stroke="{s}" stroke-width="{sw}"/>')
def dot(x,y): o.append(f'<circle cx="{x}" cy="{y}" r="2.6" fill="#222"/>')
def res_h(x,y,L=40,lab='',val=''):  # horizontal resistor from x to x+L
    a=(L-24)/2; ln(x,y,x+a,y); pts=[(x+a,y)]
    for i in range(6): pts.append((x+a+2+i*4, y+(-5 if i%2==0 else 5)))
    pts.append((x+a+24,y)); pl(pts); ln(x+a+24,y,x+L,y)
    tx(x+L/2,y-9,lab,10,'middle'); tx(x+L/2,y+17,val,9.5,'middle','#555')
def res_v(x,y,L=40,lab='',val=''):
    a=(L-24)/2; ln(x,y,x,y+a); pts=[(x,y+a)]
    for i in range(6): pts.append((x+(-5 if i%2==0 else 5), y+a+2+i*4))
    pts.append((x,y+a+24)); pl(pts); ln(x,y+a+24,x,y+L)
    tx(x+9,y+L/2-2,lab,10); tx(x+9,y+L/2+10,val,9.5,'start','#555')
def cap_v(x,y,L=36,lab='',val='',pol=True):  # vertical capacitor, top at y
    m=y+L/2; ln(x,y,x,m-4); ln(x,m+4,x,y+L); ln(x-9,m-4,x+9,m-4,w=2); 
    if pol: o.append(f'<path d="M{x-9},{m+6} Q{x},{m+1} {x+9},{m+6}" fill="none" stroke="#222" stroke-width="2"/>'); tx(x-14,m-6,'+',10,'middle')
    else: ln(x-9,m+4,x+9,m+4,w=2)
    tx(x+13,m-2,lab,10); tx(x+13,m+10,val,9.5,'start','#555')
def diode_v(x,y,L=34,up=True,lab='',val=''):  # anode at bottom if up
    m=y+L/2; ln(x,y,x,m-6); ln(x,m+6,x,y+L)
    if up: o.append(f'<path d="M{x-7},{m+6} L{x+7},{m+6} L{x},{m-6} Z" fill="#222"/>'); ln(x-7,m-6,x+7,m-6,w=2)
    else: o.append(f'<path d="M{x-7},{m-6} L{x+7},{m-6} L{x},{m+6} Z" fill="#222"/>'); ln(x-7,m+6,x+7,m+6,w=2)
    tx(x+11,m-1,lab,10); tx(x+11,m+11,val,9.5,'start','#555')
def flag(x,y,s,c='#2f6fb0',anchor='start'): tx(x,y+4,s,10.5,anchor,c,'600')


o.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="system-ui, -apple-system, Segoe UI, sans-serif">')
o.append(f'<rect width="{W}" height="{H}" fill="#fff"/>')
SEG='#c0703a'; SC='#2f6fb0'; K='#2a9d8f'; PW='#8a2be2'; RED='#d00000'

# ================= Power supply (top) =================
px, py = 40, 60
tx(px, 34, 'Power supply: a switching inverter and voltage multiplier make the chip’s negative rails from 6 V', 12.5, 'start', '#222', '700')
bx = px+30; top = py+20; bot = py+230
ln(bx, top, bx, py+90)
for (w_,yy) in [(24,py+92),(12,py+100),(24,py+108),(12,py+116)]: ln(bx-w_/2,yy,bx+w_/2,yy,w=2)
ln(bx, py+116, bx, py+170)
tx(bx-18, py+102, '6 V', 10.5, 'end'); tx(bx-18, py+115, '4 × AAA', 9.5, 'end', '#555')
ln(bx, top, 760, top, RED, 1.8); flag(766, top, '+6 V  =  VSS (pin 15)', RED)
ln(bx, py+170, bx+18, py+188); dot(bx, py+170); dot(bx, py+200); ln(bx, py+200, bx, bot)
tx(bx+24, py+190, 'S1', 10, 'start', '#222', '600'); tx(bx+24, py+202, 'on/off', 9, 'start', '#555')
ln(bx, bot, 300, bot); tx(304, bot+4, '0 V, switched', 9.5, 'start', '#555')
c3x = bx+80; dot(c3x, top); ln(c3x, top, c3x, py+105); cap_v(c3x, py+105, 40, 'C3', '33 µF'); ln(c3x, py+145, c3x, bot); dot(c3x, bot)
# IFC2
ix, iy, iw, ih = 230, py+80, 80, 100
rect(ix, iy, iw, ih, '#f8eee6', SEG, 3, 1.8)
tx(ix+iw/2, iy-8, 'IFC2  (8 pins)', 11, 'middle', SEG, '700')
tx(ix+iw/2, iy+ih/2-2, 'inverter', 10, 'middle', '#555'); tx(ix+iw/2, iy+ih/2+11, 'driver', 10, 'middle', '#555')
ln(ix-24, iy+20, ix, iy+20); tx(ix+5, iy+24, '1', 9, 'start', '#777'); ln(ix-24, iy+20, ix-24, top); dot(ix-24, top)
ln(ix-24, iy+80, ix, iy+80); tx(ix+5, iy+84, '2', 9, 'start', '#777'); ln(ix-24, iy+80, ix-24, bot); dot(ix-24, bot)
ln(ix+iw, iy+20, ix+iw+40, iy+20); tx(ix+iw-5, iy+24, '7', 9, 'end', '#777')
ln(ix+iw, iy+80, ix+iw+40, iy+80); tx(ix+iw-5, iy+84, '8', 9, 'end', '#777')
tx(ix+iw/2, iy+ih+16, 'pins 3–6 also connect to', 9, 'middle', '#777', it=True)
tx(ix+iw/2, iy+ih+28, 'scan and display lines', 9, 'middle', '#777', it=True)
# L1 primary: pin 7 up to coil, coil tap to +6
lx = ix+iw+40; cyl = py+60
ln(lx, iy+20, lx, cyl)
for k in range(6): o.append(f'<path d="M{lx+k*16},{cyl} a8,8 0 0 1 16,0" fill="none" stroke="#222" stroke-width="1.7"/>')
tx(lx-8, cyl-4, 'L1', 10.5, 'end', '#222', '700')
ln(lx+48, cyl-8, lx+48, top); dot(lx+48, top)
tx(lx+52, cyl-20, '', 9)
tx(lx+48, cyl+22, 'tapped coil', 9, 'middle', '#777', it=True)
ln(lx+96, cyl, lx+130, cyl)
mx = lx+130; dot(mx, cyl)
# D1 -> VDD
ln(mx, cyl, mx, cyl+8); diode_v(mx, cyl+8, 36, True, 'D1', '1N914')
vdd_y = cyl+44; dot(mx, vdd_y)
c1x = mx+70; ln(mx, vdd_y, mx+260, vdd_y)
dot(c1x, vdd_y); ln(c1x, top, c1x, vdd_y-36); dot(c1x, top); cap_v(c1x, vdd_y-36, 36, 'C1', '10 µF')
flag(mx+266, vdd_y, 'VDD  ≈ −8 V  (pin 11)', PW)
r5x = mx+170; dot(r5x, vdd_y); res_v(r5x, vdd_y, 50, 'R5', '4.7 kΩ')
ln(r5x, vdd_y+50, r5x, iy+80); ln(ix+iw+40, iy+80, r5x, iy+80)
tx(r5x+12, iy+76, 'feedback to IFC2', 9, 'start', '#777', it=True)
# D2 -> VGG
ln(mx, vdd_y, mx, vdd_y+50); diode_v(mx, vdd_y+50, 36, True, 'D2', '1N914')
vgg_y = vdd_y+86; dot(mx, vgg_y)
ln(mx, vgg_y, mx+260, vgg_y); flag(mx+266, vgg_y, 'VGG  ≈ −16 V  (pin 12)', PW)
c2x = mx+70; dot(c2x, vgg_y); cap_v(c2x, vgg_y, 40, 'C2', '1 µF'); ln(c2x, vgg_y+40, c2x, vgg_y+52)
tx(c2x+14, vgg_y+54, 'to the coil’s other end', 9, 'start', '#777', it=True)
tx(px, 328, 'D3 also sits on the VDD node. The multiplier is drawn simplified; rail voltages relative to the +6 V rail, from Wilson (2022).', 9.5, 'start', '#777', it=True)

ln(20, 340, W-20, 340, '#ddd', 1)

# ================= TMS0805 (centre) =================
cx, cy, cw, ch = 470, 370, 130, 340
rect(cx, cy, cw, ch, '#e8f0f8', SC, 4, 2)
tx(cx+cw/2, cy-10, 'IC1  TMS0805', 12.5, 'middle', SC, '700')
left = ['d','e','f','g','n/c','n/c','KO','KN','STEST','n/c','VDD','VGG','n/c','ØC']
right = ['VSS','D9','D8','D7','D6','D5','D4','D3','D2','D1','n/c','a','b','c']
ps = ch/14
L = lambda i: cy + ps*(i+0.5)
for i,s in enumerate(left):
    y = L(i); ln(cx-24,y,cx,y); tx(cx+6,y+4,s,10.5); tx(cx-4,y-4,str(i+1),8.5,'end','#777')
for i,s in enumerate(right):
    y = L(i); ln(cx+cw,y,cx+cw+24,y); tx(cx+cw-6,y+4,s,10.5,'end'); tx(cx+cw+4,y-4,str(15+i),8.5,'start','#777')
for i in range(4): flag(cx-28, L(i), 'abcdefg'[3+i], SEG, 'end')
for i in (11,12,13): flag(cx+cw+28, L(i), 'abc'[i-11], SEG)
for i in range(1,10): flag(cx+cw+28, L(i), right[i], SC)
flag(cx-28, L(6), 'KO', K, 'end'); flag(cx-28, L(7), 'KN', K, 'end')
flag(cx-28, L(10), 'VDD', PW, 'end'); flag(cx-28, L(11), 'VGG', PW, 'end')
flag(cx+cw+28, L(0), '+6 V', RED)
ln(cx-24, L(13), cx-44, L(13)); res_h(cx-104, L(13), 60, 'R4', '150 kΩ'); flag(cx-108, L(13), 'VDD', PW, 'end')
tx(cx-74, L(13)+30, 'clock resistor', 9, 'middle', '#555', it=True)

# ================= Keyboard (left) =================
kx, ky = 40, 400
tx(kx, 360, 'Keyboard: 18 keys on 9 scan lines × 2 sense lines', 12, 'start', '#222', '700')
topk = ['1','2','3','4','5','6','7','8','9']; botk = ['C','▼','+','−','÷','×','▲','E','0']
for k in range(9):
    x = kx + 14 + k*32
    ln(x, ky+8, x, ky+170, SC, 1.3); flag(x, ky-2, f'D{k+1}', SC, 'middle')
    for lab, yk in [(topk[k], ky+50), (botk[k], ky+120)]:
        rect(x-12, yk-12, 24, 24, '#f1efe8', '#555', 3, 1.2); tx(x, yk+4, lab, 11, 'middle', '#222', '600')
ln(kx, ky+76, kx+14+8*32+18, ky+76, K, 1.8); ln(kx, ky+146, kx+14+8*32+18, ky+146, K, 1.8)
flag(kx+14+8*32+22, ky+76, 'KN', K); flag(kx+14+8*32+22, ky+146, 'KO', K)
tx(kx, ky+196, 'A key joins its scan line to KN (digit keys)', 9.5, 'start', '#555')
tx(kx, ky+209, 'or KO (function keys); the active D line', 9.5, 'start', '#555')
tx(kx, ky+222, 'when KN or KO responds identifies it.', 9.5, 'start', '#555')

# ================= Digit drivers and display (right) =================
gx, gy, gw, gh = 735, 400, 92, 280
rect(gx, gy, gw, gh, '#f8eee6', SEG, 3, 1.8)
tx(gx+gw/2, gy-10, 'IFC1  (16 pins)', 11, 'middle', SEG, '700')
tx(gx+gw/2, gy+gh/2-6, 'digit', 10, 'middle', '#555'); tx(gx+gw/2, gy+gh/2+8, 'drivers', 10, 'middle', '#555')
for k in range(9):
    y = gy+22+k*30; ln(gx-26, y, gx, y); flag(gx-30, y, f'D{k+1}', SC, 'end')
dx, dy, dw, dh = 930, 400, 140, 280
rect(dx, dy, dw, dh, '#2a0d14', '#555', 6, 1.6)
tx(dx+dw/2, dy-10, 'Bowmar LED display', 11.5, 'middle', '#222', '700')
for k in range(9):
    y = gy+22+k*30
    if k in (6, 7):
        ln(gx+gw, y, gx+gw+20, y); res_h(gx+gw+20, y, 50, ('R2  470 Ω' if k == 6 else 'R1  100 Ω'), ''); ln(gx+gw+70, y, dx, y)
    else:
        ln(gx+gw, y, dx, y)
    tx(dx+8, y+4, f'digit {k+1}', 9.5, 'start', '#ffb3b3')
segs = ['a','b','c','d','e','f','g','dp']
for k,s in enumerate(segs):
    x = dx+10 + k*17; ln(x, dy+dh, x, dy+dh+22); flag(x, dy+dh+32, s, SEG, 'middle')
tx(dx+dw/2, dy+dh+54, 'segment lines, shared', 9.5, 'middle', '#555')
tx(dx+dw/2, dy+dh+67, 'by all nine digits', 9.5, 'middle', '#555')
tx(gx-30, dy+dh+30, 'IFC2 also drives some digit lines;', 9, 'start', '#777', it=True)
tx(gx-30, dy+dh+42, 'both drivers are drawn as one block.', 9, 'start', '#777', it=True)

tx(20, H-30, 'Coloured labels are net names: every pin or line carrying the same label is connected. Segment lines a–g run straight from IC1 to the display.', 9.5, 'start', '#555')
tx(20, H-14, 'Redrawn and simplified from the schematic in the kit manual (scan: Datamath Calculator Museum), as published by A. Wilson, Retro Repairs and Refurbs (2022).', 9.5, 'start', '#555', it=True)
o.append('</svg>')
open('schematic.svg','w').write('\n'.join(o))
