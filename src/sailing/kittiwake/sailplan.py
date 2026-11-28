"""Approximate sail plan of the Kittiwake 14 gaff yawl cutter (side view).
Published totals only: length on deck 14 ft 3 in (4.34 m), overall with spars 21 ft (6.4 m), working sail area 135 sq ft.
The split between sails and their shapes are estimates in typical gaff-yawl proportions; each sail is stretched
away from its luff until it has its estimated area. x (m) aft from the stem head, y (m) up from the waterline."""
import json, math
FT2 = 0.09290304
def area(p): return 0.5*abs(sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p))))
def centroid(p):
    a=cx=cy=0
    for i in range(len(p)):
        x0,y0=p[i];x1,y1=p[(i+1)%len(p)];c=x0*y1-x1*y0;a+=c;cx+=(x0+x1)*c;cy+=(y0+y1)*c
    a/=2;return [cx/(6*a),cy/(6*a)]
def stretch(p, luff, target):
    """move non-luff points away from the luff line so the area hits target (area is linear in that distance)"""
    (ax,ay),(bx,by)=p[luff[0]],p[luff[1]]; L=math.hypot(bx-ax,by-ay); nx,ny=(by-ay)/L,-(bx-ax)/L
    k=target/area(p); q=[]
    for i,(x,y) in enumerate(p):
        if i in luff: q.append([x,y]); continue
        d=(x-ax)*nx+(y-ay)*ny; q.append([x+(k-1)*d*nx, y+(k-1)*d*ny])
    return [[round(x,3),round(y,3)] for x,y in q]
MAST, MIZ = 1.45, 4.18
raw = {  # first point(s) = luff
 "main":      ([[1.50,0.95],[1.50,3.50],[3.30,4.80],[4.00,1.00]], (3,0), 81),
 "mizzen":    ([[4.22,0.85],[4.22,3.40],[5.30,1.00]], (0,2), 15),
 "staysail":  ([[0.00,0.72],[1.40,3.35],[1.25,1.00]], (0,1), 20),
 "jib":       ([[-0.55,0.66],[1.40,3.75],[0.95,1.10]], (0,1), 19),
 "flying jib":([[-1.00,0.68],[1.40,4.30],[0.75,1.55]], (0,1), 12),
 "topsail":   ([[1.52,3.72],[1.52,5.20],[2.75,4.63]], (0,1), None),
}
sails={}
for k,(p,l,t) in raw.items():
    q=stretch(p,l,t*FT2) if t else p; sails[k]={"poly":q,"area_ft2":round(area(q)/FT2,1),"ce":[round(c,3) for c in centroid(q)]}
    print(f"{k:10s} {sails[k]['area_ft2']:5.1f}  ce {sails[k]['ce']}  {q}")
print("working", sum(sails[k]['area_ft2'] for k in ["main","mizzen","staysail","jib"]))
geo={"sails":sails,"mast":[MAST,0.25,5.22],"mizzenmast":[MIZ,0.3,3.55],"bowsprit":[-1.06,0.0],"bumkin":[4.34,5.34]}
json.dump(geo,open("sailplan.json","w"))
