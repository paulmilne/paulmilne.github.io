"""Figures for the Escape and Evasion series: on foot, at sea, by car, by air."""
import json, math, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Circle
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150,'axes.grid':True,'grid.alpha':.25,'legend.frameon':False})
C1,C2,C3,GR,BR,PU='#1f5fa8','#d9622b','#2a9d6f','#888888','#b08d3c','#7b4fa3'
FOOT,SEA,CAR,AIR=('../../intelligence/escape-on-foot/','../../intelligence/escape-at-sea/','../../intelligence/escape-by-car/','../../intelligence/escape-by-air/')
S=json.load(open('search_results.json')); P=json.load(open('pursuit_results.json')); E=json.load(open('escape_results.json'))
def save(fig,path): fig.tight_layout(); fig.savefig(path); plt.close(fig)

# ================= ON FOOT =================
c=np.linspace(0,3.2,200); r=S['random']
fig,ax=plt.subplots(figsize=(7.2,4))
ax.plot(c,np.minimum(c,1),color=C3,lw=2,label='perfect parallel sweeps: min(c, 1)')
ax.plot(c,1-np.exp(-c),color=C1,lw=2,label="random search, Koopman: 1 − e^(−c)")
ax.plot(r['c'],r['sim'],'o',color=C2,label='simulated random tracks (1,000 each)')
ax.set_xlabel('coverage c = sweep width × distance covered ÷ area'); ax.set_ylabel('probability of finding the target'); ax.set_ylim(0,1.05)
ax.legend(fontsize=8.5,loc='lower right'); ax.set_title('Covering an area once with random tracks finds the target only 63% of the time',fontsize=10)
save(fig,FOOT+'fig_random.png')

m=S['moving']
fig,ax=plt.subplots(figsize=(7,3.6))
ax.plot(m['t'],m['P'],color=C1,lw=2); ax.set_xlabel('hours since the escaper was last seen (speed up to 1 unit per hour)')
ax.set_ylabel('chance he is inside the area searched'); ax.set_title(f"A search of radius {m['r']:.0f} around the last sighting: the chance falls as 1/t²",fontsize=10)
save(fig,FOOT+'fig_moving.png')

lm=P['lionman']; fig,ax=plt.subplots(1,3,figsize=(13,4.3))
for a,key,ttl in ((ax[0],'radius|boundary',"lion keeps to the man's radius;\nman runs round the edge: caught"),(ax[1],'pursuit|boundary','lion runs straight at the man;\nman runs round the edge: never caught')):
    tr=np.array(lm[key]['traj']); a.add_patch(Circle((0,0),1,fill=False,color=GR)); a.plot(tr[:,2],tr[:,3],color=C1,lw=1.5,label='man'); a.plot(tr[:,0],tr[:,1],color=C2,lw=1.5,label='lion')
    a.plot(0,0,'o',color=C2,ms=4); a.plot(0.3,0,'o',color=C1,ms=4); a.set_aspect('equal'); a.set_xlim(-1.1,1.1); a.set_ylim(-1.1,1.1); a.set_title(ttl,fontsize=9.5); a.legend(fontsize=8,loc='lower left'); a.grid(False)
legs=np.array(P['besicovitch_legs']); ax[2].semilogy(legs[:,0],legs[:,2],'o-',color=C1)
ax[2].set_xlabel('start of Besicovitch leg'); ax[2].set_ylabel('distance between lion and man'); ax[2].set_xticks(legs[:,0])
ax[2].set_title("Besicovitch's man against the radius lion:\nnever caught, but the margin collapses",fontsize=9.5)
save(fig,FOOT+'fig_lionman.png')

ro=E['rollup']; fig,ax=plt.subplots(figsize=(7.6,4.2))
for (k,v),col in zip(ro.items(),[C2,BR,C1]): ax.plot(v['b'],v['arrests'],'o-',color=col,lw=2,label=f"{k} (a message crosses the line in {v['diameter']} hops)")
ax.set_xlabel('chance that an arrested helper gives away each contact'); ax.set_ylabel('helpers arrested after one arrest (of 30)')
ax.legend(fontsize=8.3,loc='center right'); ax.set_ylim(0,34); ax.set_title('Compartments limit a roll-up, at the price of slower communication',fontsize=10)
save(fig,FOOT+'fig_rollup.png')

# ================= AT SEA =================
Pm=np.array(S['prior']); A=np.array(S['alloc_map_200'])
fig,ax=plt.subplots(1,3,figsize=(12,4),gridspec_kw=dict(width_ratios=[1,1,1.15]))
im=ax[0].imshow(Pm,cmap='Oranges',origin='lower'); ax[0].set_title('prior from three loss scenarios',fontsize=9.5)
im2=ax[1].imshow(A,cmap='Blues',origin='lower'); ax[1].set_title('optimal effort for 200 cell-sweeps',fontsize=9.5)
for a in ax[:2]: a.grid(False); a.set_xticks([]); a.set_yticks([])
fig.colorbar(im,ax=ax[0],fraction=0.046); fig.colorbar(im2,ax=ax[1],fraction=0.046,label='sweeps')
al=S['alloc']
for k,col in (('optimal',C1),('proportional to prior',BR),('uniform over the circle',GR)): ax[2].plot(al['Z'],al[k],'o-',color=col,label=k)
ax[2].set_xscale('log'); ax[2].set_xlabel('total effort (cell-sweeps)'); ax[2].set_ylabel('probability of detection'); ax[2].legend(fontsize=8.5); ax[2].set_title('the same effort, allocated three ways',fontsize=9.5)
save(fig,SEA+'fig_allocation.png')

Sn=S['snaps']; keys=sorted(Sn,key=int); tx,ty=S['snap_target']
fig,ax=plt.subplots(1,len(keys),figsize=(11.5,3.9))
for a,k in zip(ax,keys):
    a.imshow(np.array(Sn[k]),cmap='Oranges',origin='lower'); a.plot(tx,ty,'x',color=C1,ms=9,mew=2); a.grid(False); a.set_xticks([]); a.set_yticks([])
    a.set_title('prior' if k=='0' else f'after {k} unsuccessful looks',fontsize=9.5)
fig.suptitle(f"Bayesian search: each failed look lowers that cell and raises the rest. The wreck (×) was found on look {S['snap_found']}.",fontsize=10)
save(fig,SEA+'fig_bayes_run.png')

d=E['danger']; fig,ax=plt.subplots(figsize=(7.2,3.9))
ax.plot(d['v'],d['width'],'o-',color=C1,lw=2); ax.axvline(8,color=GR,ls=':'); ax.text(8.2,9.6,'submarine submerged speed 8 knots',fontsize=8,color=GR)
ax.set_xlabel('ship speed (knots)'); ax.set_ylabel('width of the danger zone (miles)'); ax.set_ylim(0,10.5)
ax.set_title("Pye's 1918 analysis: speed above the submarine's submerged speed shrinks the danger zone",fontsize=10)
save(fig,SEA+'fig_danger.png')

z=E['zigzag']; fig,ax=plt.subplots(figsize=(7.6,4))
for rr,col in (('400',C3),('1000',C1),('2000',C2)): ax.plot(z['alpha'],z[rr],'o-',color=col,lw=2,label=f'torpedo fired at {rr} yards')
ax.plot(z['alpha'],z['advance'],'k--',lw=1.2,label='speed of advance along the base course')
ax.set_xlabel('zigzag: turn either side of the base course (degrees)'); ax.set_ylabel('fraction'); ax.set_ylim(0.45,1.02); ax.legend(fontsize=8.5,loc='lower left')
ax.set_title('Zigzagging costs a distant torpedo shot a little accuracy, and the ship a lot of progress',fontsize=10)
save(fig,SEA+'fig_zigzag.png')

cv=E['convoy']; fig,ax=plt.subplots(1,2,figsize=(11,3.9))
ax[0].plot(cv['N'],cv['loss_pct'],'o-',color=C2,lw=2); ax[0].set_xlabel('ships in the convoy'); ax[0].set_ylabel('% of ships lost per attack')
ax[0].set_title('If each attack sinks the same number of ships (two here),\nthe share lost falls as 1/N',fontsize=9.5)
ax[1].plot(cv['N'],cv['escorts_rule'],'o-',color=GR,lw=2,label='the old 3 + N/10 rule'); ax[1].plot(cv['N'],cv['escorts_perimeter'],'s-',color=C1,lw=2,label='same escort density round the perimeter (∝ √N)')
ax[1].set_xlabel('ships in the convoy'); ax[1].set_ylabel('escorts'); ax[1].legend(fontsize=8.5); ax[1].set_title('escorts guard a perimeter, which grows like √N',fontsize=9.5)
save(fig,SEA+'fig_convoy.png')

ru=E['routing']; pd=np.array(ru['p']); fig,ax=plt.subplots(1,2,figsize=(12,4),gridspec_kw=dict(width_ratios=[1.7,1]))
ax[0].imshow(pd,cmap='Reds',origin='lower',vmax=0.25); ax[0].grid(False); ax[0].set_xticks([]); ax[0].set_yticks([])
ax[0].plot([0,79],[20,20],color=GR,lw=2,ls='--',label=f"direct route: detected with probability {ru['straight']['pdetect']:.0%}")
pth=np.array(ru['evasive']['path']); ax[0].plot(pth[:,1],pth[:,0],color=C1,lw=2.2,label=f"evasive route: {ru['evasive']['pdetect']:.0%}, {100*(ru['evasive']['length']/ru['straight']['length']-1):.0f}% further")
ax[0].legend(fontsize=8.3,loc='upper left'); ax[0].set_title('a convoy routed through the thin stretches of three patrol lines',fontsize=9.5)
tr=np.array(ru['trade']); ax[1].plot(100*tr[:,1],tr[:,2],'o-',color=C1); ax[1].set_xlabel('extra distance (%)'); ax[1].set_ylabel('probability of being sighted'); ax[1].set_title('distance bought against detection',fontsize=9.5)
save(fig,SEA+'fig_routing.png')

# ================= BY CAR =================
ch=P['chauffeur_sim']; b=P['chauffeur_barrier']
fig,ax=plt.subplots(figsize=(7.4,4.4))
G,L=np.meshgrid(ch['g'],ch['lR'],indexing='ij'); Cc=np.array(ch['captured'])
ax.scatter(G[Cc==1],L[Cc==1],s=12,color=C2,label='simulation: captured'); ax.scatter(G[Cc==0],L[Cc==0],s=12,facecolor='none',edgecolor=C1,label='simulation: escaped')
ax.plot(b['g'],b['lR'],color='k',lw=2,label="Isaacs's barrier: √(1−γ²) + γ arcsin γ − 1")
ax.set_xlabel('γ = pedestrian speed ÷ car speed'); ax.set_ylabel('capture radius ÷ turning radius'); ax.set_ylim(0,0.62); ax.legend(fontsize=8.5,loc='upper left')
ax.set_title('The homicidal chauffeur: capture above the curve, escape below it',fontsize=10)
save(fig,CAR+'fig_chauffeur.png')

cm=P['containment_map']; n=cm['n']; Sset=set(cm['S']); cut=set(cm['cut']); co=P['containment']
fig,ax=plt.subplots(1,2,figsize=(12,5),gridspec_kw=dict(width_ratios=[1,1.1]))
xy=lambda v:(v%n,v//n)
for a2,b2 in cm['edges']:
    (x1,y1),(x2,y2)=xy(a2),xy(b2); ax[0].plot([x1,x2],[y1,y2],color='#ccc',lw=0.6,zorder=1)
ax[0].scatter(*zip(*[xy(v) for v in Sset]),s=10,color=C2,zorder=2,label='junctions the fugitive could have reached')
ax[0].scatter(*zip(*[xy(v) for v in cut]),s=40,marker='s',color=C1,zorder=3,label=f'minimum cordon: {len(cut)} roadblocks')
ax[0].set_aspect('equal'); ax[0].axis('off'); ax[0].set_xlim(8,32); ax[0].set_ylim(8,32); ax[0].legend(fontsize=8,loc='lower left',bbox_to_anchor=(0,-0.08))
ax[0].set_title('12 time units after the escape',fontsize=9.5)
t=[c2['t'] for c2 in co]; ax[1].plot(t,[c2['area'] for c2 in co],'o-',color=C2,label='junctions to search (grows like t²)'); ax[1].plot(t,[c2['cordon'] for c2 in co],'s-',color=C1,label='roadblocks to enclose them (grows like t)')
ax[1].set_xlabel('time since escape'); ax[1].set_ylabel('count'); ax[1].legend(fontsize=8.5); ax[1].set_title('Search grows with the area, containment with the perimeter',fontsize=9.5)
save(fig,CAR+'fig_containment.png')

it=E['interdiction']; tr=np.array(it['trace'])
fig,ax=plt.subplots(figsize=(7.2,3.9))
ax.plot(tr[:,0],tr[:,1],color=C2,lw=2,label="evader's mix of routes holds it to at most…"); ax.plot(tr[:,0],tr[:,2],color=C1,lw=2,label="police's mix of roadblocks guarantees at least…")
ax.axhline(1/it['cut'],color='k',ls='--',lw=1.2,label=f"1 ÷ cordon size = 1/{it['cut']}")
ax.set_xlabel('rounds of fictitious play'); ax.set_ylabel('chance one roadblock stops the evader'); ax.set_ylim(0,0.12); ax.legend(fontsize=8.5)
ax.set_title('One roadblock against an unpredictable driver: the game value is 1/c',fontsize=10)
save(fig,CAR+'fig_interdiction.png')

# ================= BY AIR =================
sq=S['sequential']; af=S['af447']
fig,ax=plt.subplots(1,2,figsize=(12.5,4.2))
names=list(sq); y=np.arange(len(names))
ax[0].barh(y,[sq[k]['mean'] for k in names],color=[C1,BR,GR,C2,PU],alpha=.85); ax[0].plot([sq[k]['median'] for k in names],y,'k|',ms=14,mew=2)
ax[0].set_yticks(y); ax[0].set_yticklabels(names,fontsize=8.5); ax[0].invert_yaxis(); ax[0].set_xlabel('looks until found (bar: mean; tick: median)'); ax[0].set_title('strategies, detection probability 0.7 per look',fontsize=9.5)
nm=list(af); y=np.arange(len(nm))
ax[1].barh(y,[af[k]['mean'] for k in nm],color=[C2,BR,C1],alpha=.85); ax[1].plot([af[k]['median'] for k in nm],y,'k|',ms=14,mew=2)
ax[1].set_yticks(y); ax[1].set_yticklabels(nm,fontsize=8.5); ax[1].invert_yaxis(); ax[1].set_xlabel('looks until found (bar: mean; tick: median)'); ax[1].set_title('after a beacon search heard nothing\n(the beacons had failed)',fontsize=9.5)
save(fig,AIR+'fig_strategies.png')

es=E['empty_search']; fig,ax=plt.subplots(figsize=(6.8,4.2))
for q,col in (('0.5',BR),('0.8',C1),('0.95',C2)): ax.plot(es['Pin'],es[q],color=col,lw=2,label=f'detection probability {q}')
ax.plot([0,1],[0,1],color=GR,ls=':'); ax.set_xlabel('prior probability the wreck is in the searched area'); ax.set_ylabel('probability after searching it and finding nothing')
ax.legend(fontsize=8.5); ax.set_title('What an empty search is worth',fontsize=10)
save(fig,AIR+'fig_empty_search.png')

fig,ax=plt.subplots(1,2,figsize=(11,4.6),gridspec_kw=dict(width_ratios=[1,1.3]))
for (k,dd),col in zip(P['pursuit'].items(),[C2,BR,C1,C3]):
    pth=np.array(dd['path']); ax[0].plot(pth[:,0],pth[:,1],color=col,lw=1.8,label=f'{k}× faster: caught at y = {float(k)/(float(k)**2-1):.2f}')
ax[0].plot([0,0],[0,2.9],color='k',lw=1.2); ax[0].text(0.05,2.6,'target flies up the y-axis;\npursuer starts at (1, 0)',fontsize=8)
ax[0].set_xlim(-0.1,1.1); ax[0].set_ylim(0,3); ax[0].set_title('curves of pursuit (Bouguer, 1732)',fontsize=9.5); ax[0].legend(fontsize=8,loc='center right')
k=np.linspace(1.05,4,200); ax[1].plot(k,k/np.sqrt(k*k-1),color=C1,lw=2)
ax[1].set_xlabel('pursuer speed ÷ target speed'); ax[1].set_ylabel('time by pure pursuit ÷ time by interception'); ax[1].set_ylim(1,3.5)
ax[1].set_title('chasing where the target is, not where it will be,\ncosts most when the pursuer is barely faster',fontsize=9.5)
save(fig,AIR+'fig_pursuit.png')

fi=E['fighter']; fig,ax=plt.subplots(figsize=(7,3.9))
ax.bar([str(a2) for a2 in fi['A']],[100*f for f in fi['frac']],color=C1,alpha=.85)
ax.set_xlabel("bomber's weave: heading swing either side (degrees), 12-second period"); ax.set_ylabel('% of time the fighter has a firing solution')
ax.set_title('A toy night fighter against a weaving bomber',fontsize=10); ax.grid(axis='x',visible=False)
save(fig,AIR+'fig_fighter.png')
print('ok')
