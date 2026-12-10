"""Figures for 'Search and Rescue' (Part 12)."""
import json, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150,'axes.grid':True,'grid.alpha':.25,'legend.frameon':False})
C1,C2,C3,GR,BR,PU='#1f5fa8','#d9622b','#2a9d6f','#888888','#b08d3c','#7b4fa3'
OUT='../../intelligence/search-and-rescue/'; R=json.load(open('sar_results.json')); M=np.load('sar_map.npz')
def save(fig,p): fig.tight_layout(); fig.savefig(p); plt.close(fig)
N=M['ELEV'].shape[0]; CELL=0.05; LKP=(80,80); CAT={'hiker':C1,'dementia':C2,'child':C3}

def base(ax, fade=1.0):
    E=M['ELEV']; gy,gx=np.gradient(E); shade=np.clip(.75+.02*(gx-gy),.45,1)[...,None]
    img=np.ones((N,N,3))*np.array([.80,.87,.76])
    img[M['OPEN']]=[.93,.92,.80]; img[M['BRUSH']]=[.62,.70,.52]
    img=img*shade; img[M['WATER']]=[.62,.78,.92]; img[M['TRAIL']]=[.55,.36,.20]; img[M['ROAD']]=[.35,.35,.35]
    img=1-(1-img)*fade
    ax.imshow(img,origin='lower',extent=[0,N*CELL,0,N*CELL],interpolation='nearest')
    ax.plot(LKP[0]*CELL,LKP[1]*CELL,marker='*',ms=13,color='k',mec='w',zorder=5)
    ax.set_xticks([0,2,4,6,8]); ax.set_yticks([0,2,4,6,8]); ax.grid(False); ax.set_xlabel('km')

# 1. walking without the sun
ci=R['circles']; fig,ax=plt.subplots(1,3,figsize=(11,3.9))
for k,c in (('sun visible',BR),('overcast',C1)):
    for i,(x,y) in enumerate(ci[k]['tracks']): ax[0].plot(np.array(x)/1000,np.array(y)/1000,color=c,lw=1,alpha=.85,label=k if i==0 else None)
ax[0].plot(0,0,'k*',ms=10); ax[0].set_aspect('equal'); ax[0].set_ylim(-3,3); ax[0].set_xlabel('km'); ax[0].legend(fontsize=8.5,loc='lower left')
ax[0].set_title('Six kilometres of walking,\nsun visible or overcast',fontsize=9.5)
for x,y in ci['blindfolded']['tracks']: ax[1].plot(np.array(x),np.array(y),color=PU,lw=1)
ax[1].plot(0,0,'k*',ms=10); ax[1].set_aspect('equal'); ax[1].set_xlabel('metres'); ax[1].set_title('Blindfolded: 6 km of walking\nstays within a few hundred metres',fontsize=9.5)
for k,c in (('sun visible',BR),('overcast',C1),('blindfolded',PU)):
    ax[2].loglog(np.array(ci[k]['walked'])/1000,np.array(ci[k]['median_disp'])/1000,'o-',color=c,label=k,ms=4)
ax[2].loglog([.001,6],[.001,6],':',color=GR,lw=1); ax[2].text(.9,.55,'straight line',fontsize=8,color=GR,rotation=33)
ax[2].set_xlabel('distance walked (km)'); ax[2].set_ylabel('median distance from start (km)'); ax[2].legend(fontsize=8.5)
ax[2].set_title('Displacement grows like the square root\nonce the heading has wandered',fontsize=9.5)
save(fig,OUT+'fig_circles.png')

# 2. the landscape, tracks and where each category ends up
fig,ax=plt.subplots(1,3,figsize=(12,4.4))
for a,c in zip(ax,('hiker','dementia','child')):
    base(a,.75); fin=M[f'{c}_true'][-1][:, :1500]
    a.scatter((fin[0]+np.random.default_rng(0).uniform(-.4,.4,fin.shape[1]))*CELL,(fin[1]+np.random.default_rng(1).uniform(-.4,.4,fin.shape[1]))*CELL,s=1.2,color=CAT[c],alpha=.45,lw=0)
    for tr in M[f'{c}_tracks'][:4]: a.plot(tr[:,0]*CELL,tr[:,1]*CELL,color='k',lw=.8,alpha=.8)
    d=R['distances'][c]
    a.set_title(f"{c}: median {d['50']:.1f} km from the start,\n{d['on_linear']:.0%} end on a trail, road or bank",fontsize=9.5)
ax[0].set_ylabel('km')
save(fig,OUT+'fig_landscape.png')

# 3. value of the prior
P=R['priors']; cats=['hiker','dementia','child']; E='50'
keys=[('perfect knowledge',GR),('behaviour model (right profile)',C1),('distance rings only',C3),('uniform disc (95% radius)',BR)]
fig,ax=plt.subplots(figsize=(8.8,4)); x=np.arange(3); w=.17
for i,(k,c) in enumerate(keys): ax.bar(x+(i-2)*w,[P[cc][k][E] for cc in cats],w,color=c,label=k)
wrong=[np.mean([v[E] for kk,v in P[cc].items() if 'as if' in kk]) for cc in cats]
ax.bar(x+2*w,wrong,w,color=C2,label='behaviour model, wrong category (mean)')
ax.set_xticks(x); ax.set_xticklabels(cats); ax.set_ylabel('probability of success'); ax.grid(axis='x',visible=False)
ax.legend(fontsize=8,loc='upper left'); ax.set_title('Probability of finding the subject with 50 team-hours, by the prior used to plan',fontsize=10)
save(fig,OUT+'fig_priors.png')

# 4. Bayesian update for the hiker
U=M['UNIT']; B=M['BLOCK']; area=np.bincount(U[~B],minlength=len(R['bayes']['prior']))
def dens(v): v=np.array(v); d=np.where(B,np.nan,(v/np.maximum(area,1))[U]); return d
cm=LinearSegmentedColormap.from_list('h',['#ffffff00','#f6c445','#d9622b','#7a1f0f'])
fig,ax=plt.subplots(1,3,figsize=(12,4.4))
for a,(v,t) in zip(ax,((R['bayes']['prior'],'Probability of area before searching'),(R['bayes']['effort'],'Optimal plan: 50 team-hours'),(R['bayes']['posterior'],'After an unsuccessful first day'))):
    base(a,.55); d=np.sqrt(dens(v)); a.imshow(np.ma.masked_invalid(d/np.nanmax(d)),origin='lower',extent=[0,8,0,8],cmap=cm if 'plan' not in t else 'Blues',alpha=.85,vmin=0,vmax=1 if 'plan' not in t else 1,interpolation='nearest')
    a.set_title(t,fontsize=9.5)
ax[0].set_ylabel('km')
save(fig,OUT+'fig_bayes.png')

# 5. the subject's part (child, stationary planner)
S=R['subject']['child']; hrs=np.arange(1,R['params']['HRS']+1); fig,ax=plt.subplots(figsize=(8,4.2))
for mv,ls in (('stays put','-'),('keeps moving','--')):
    for rs,c in (('answers calls',C3),('normal',C1),('hides from searchers',C2)):
        ax.plot(hrs,S[f'stationary planner | {mv} | {rs}'],ls,color=c,label=f'{mv}, {rs}')
ax.set_xlabel(f"hours of searching ({R['params']['EH']} team-hours an hour, from {R['params']['T0']} h after the child was last seen)"); ax.set_ylabel('probability found')
ax.set_ylim(0,1); ax.legend(fontsize=8.5,ncol=2,loc='lower right'); ax.set_title('A lost child: answering the searchers matters more than staying put',fontsize=10)
save(fig,OUT+'fig_subject.png')
pr=np.array(R['bayes']['prior']); po=np.array(R['bayes']['posterior']); lin=np.arange(len(pr))%2==1
print('linear share before/after', pr[lin].sum(), po[lin].sum())
