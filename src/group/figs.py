import math, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.stats import poisson
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150,'axes.grid':True,'grid.alpha':.25,'legend.frameon':False})
C1,C2,C3,GR,PU,BR='#1f5fa8','#d9622b','#2a9d6f','#888888','#7b4fa3','#b08d3c'
OUT='../../explainers/group-theory/'; L='ABCDEFGH'
def cycles(p):
    seen=set(); out=[]
    for i in range(len(p)):
        if i in seen: continue
        c=[]; j=i
        while j not in seen: seen.add(j); c.append(j); j=p[j]
        out.append(c)
    return out
def draw_cycles(ax, p, cols=(C1,C2,C3,PU,BR), title='', cyc=None):
    x0=0
    for k,c in enumerate(cyc if cyc is not None else cycles(p)):
        r=0.35+0.12*len(c); cx=x0+r; x0=cx+r+0.5; col=cols[k%len(cols)]
        th=np.pi/2-2*np.pi*np.arange(len(c))/len(c); xs,ys=cx+r*np.cos(th),r*np.sin(th)
        for i in range(len(c)):
            j=(i+1)%len(c)
            if len(c)==1:
                ax.add_patch(matplotlib.patches.FancyArrowPatch((xs[0]-.12,ys[0]+.15),(xs[0]+.12,ys[0]+.15),connectionstyle='arc3,rad=-1.6',arrowstyle='-|>',mutation_scale=10,color=col,lw=1.3))
            else:
                ax.add_patch(matplotlib.patches.FancyArrowPatch((xs[i],ys[i]),(xs[j],ys[j]),connectionstyle='arc3,rad=-0.25',arrowstyle='-|>',mutation_scale=11,color=col,lw=1.4,shrinkA=9,shrinkB=9))
        for x,y,v in zip(xs,ys,c): ax.text(x,y,L[v],ha='center',va='center',fontsize=10,fontweight='bold',bbox=dict(boxstyle='circle,pad=0.25',fc='white',ec=col))
    ax.set_xlim(-0.3,x0); ax.set_ylim(-1.5,1.5); ax.set_aspect('equal'); ax.axis('off'); ax.set_title(title,fontsize=10)

# 1. two-line and cycle notation
s=[3,7,6,5,2,0,4,1]   # sigma(i)
fig,ax=plt.subplots(1,2,figsize=(11.5,3.2),gridspec_kw=dict(width_ratios=[1,1.3]))
for i in range(8):
    ax[0].text(i,1,L[i],ha='center',fontsize=12,fontweight='bold'); ax[0].text(i,0,L[s[i]],ha='center',fontsize=12,fontweight='bold',color=C1)
    ax[0].annotate('',xy=(i,0.3),xytext=(i,0.85),arrowprops=dict(arrowstyle='-|>',color=GR,lw=1))
ax[0].set_xlim(-.6,7.6); ax[0].set_ylim(-.4,1.5); ax[0].axis('off'); ax[0].set_title('Two-line notation: each letter, with its image below it',fontsize=10)
draw_cycles(ax[1],s,title='Cycle notation: σ = (A D F)(B H)(C G E)')
fig.tight_layout(); fig.savefig(OUT+'fig_notation.png'); plt.close(fig)

# 2. conjugation relabels
t=[2,4,3,6,5,0,1,7]; ti=np.argsort(t); c=[t[s[ti[x]]] for x in range(8)]   # tau sigma tau^-1
fig,ax=plt.subplots(1,2,figsize=(11.5,3))
draw_cycles(ax[0],s,title='σ = (A D F)(B H)(C G E)')
draw_cycles(ax[1],c,title='τστ⁻¹: the same shape, each letter renamed by τ',cyc=[[t[v] for v in cy] for cy in cycles(s)])
fig.text(0.5,0.04,'τ:  '+'   '.join(f'{L[i]}→{L[t[i]]}' for i in range(8)),ha='center',fontsize=9.5,family='monospace',color='#444')
fig.tight_layout(rect=(0,0.08,1,1)); fig.savefig(OUT+'fig_conjugation.png'); plt.close(fig)
print('conj cycles', [[L[v] for v in cy] for cy in cycles(c)])

# 3. two reflections make a rotation
fig,ax=plt.subplots(1,3,figsize=(11.5,3.8))
sq=np.array([[1,1],[-1,1],[-1,-1],[1,-1]])*1.0; labs='1234'
def refl(theta): c,s_=math.cos(2*theta),math.sin(2*theta); return np.array([[c,s_],[s_,-c]])
X,Y=refl(0),refl(math.pi/4)
for a,(M,title,lines) in zip(ax,[(np.eye(2),'start',[]),(X,'after X: reflect in the horizontal',[0]),(Y@X,'after X then Y (diagonal):\nY X is a rotation by 90°',[0,math.pi/4])]):
    pts=sq@M.T; a.fill(*np.r_[pts,pts[:1]].T,color='#e8f0fa',ec=C1,lw=1.5)
    for p,l in zip(pts,labs): a.text(*(p*1.18),l,ha='center',va='center',fontsize=11,fontweight='bold')
    for th,col in zip(lines,[C1,C2]): a.plot([-1.7*math.cos(th),1.7*math.cos(th)],[-1.7*math.sin(th),1.7*math.sin(th)],'--',color=col,lw=1.3)
    a.set_xlim(-1.9,1.9); a.set_ylim(-1.9,1.9); a.set_aspect('equal'); a.axis('off'); a.set_title(title,fontsize=9.5)
ax[2].annotate('',xy=(-0.45,0.45),xytext=(0.45,-0.45),arrowprops=dict(arrowstyle='-|>',connectionstyle='arc3,rad=-0.9',color=C3,lw=2))
ax[2].text(0.15,-0.75,'90°',color=C3,fontsize=10,fontweight='bold')
fig.suptitle('Two reflections in mirrors at angle θ compose to a rotation by 2θ',fontsize=10.5)
fig.tight_layout(); fig.savefig(OUT+'fig_reflections.png'); plt.close(fig)

# 4. product of two fixed-point-free involutions: paired cycles on a circle of 12 letters
rng=np.random.default_rng(3); n=12
def fpf_inv(rng,n):
    p=rng.permutation(n); x=np.arange(n)
    for a,b in p.reshape(-1,2): x[a],x[b]=b,a
    return x
for seed in range(50):
    r=np.random.default_rng(seed); Xp,Yp=fpf_inv(r,n),fpf_inv(r,n); P=Xp[Yp]; cl=sorted(len(cc) for cc in cycles(P))
    if len(cl)==4 and cl[0]==2: break
LL='ABCDEFGHIJKL'; ang=np.pi/2-2*np.pi*np.arange(n)/n; pos=np.c_[np.cos(ang),np.sin(ang)]
fig,ax=plt.subplots(1,2,figsize=(11.5,5))
for a,b in {tuple(sorted((i,Xp[i]))) for i in range(n)}: ax[0].plot(*pos[[a,b]].T,color=C1,lw=2)
for a,b in {tuple(sorted((i,Yp[i]))) for i in range(n)}: ax[0].plot(*pos[[a,b]].T,color=C2,lw=2,ls='--')
for i in range(n): ax[0].text(*(pos[i]*1.0),LL[i],ha='center',va='center',fontsize=10,fontweight='bold',bbox=dict(boxstyle='circle,pad=0.25',fc='white',ec='#444'))
ax[0].set_aspect('equal'); ax[0].axis('off'); ax[0].set_xlim(-1.3,1.3); ax[0].set_ylim(-1.3,1.3)
ax[0].set_title('X (solid) and Y (dashed): each swaps all 12 letters in pairs',fontsize=10)
cyc=cycles(P); cols=[C3,PU,BR,C1,C2,GR]
# draw the cycles of XY as polygons; X maps each cycle onto its partner
y0=0; ax[1].axis('off'); ax[1].set_xlim(-1.3,3.6); ax[1].set_ylim(-0.5,len(cyc)*0.95)
for k,cc in enumerate(sorted(cyc,key=len,reverse=True)):
    y=len(cyc)*0.95-0.8-k*0.95
    for i,v in enumerate(cc):
        ax[1].text(i*0.55,y,LL[v],ha='center',va='center',fontsize=11,fontweight='bold',bbox=dict(boxstyle='circle,pad=0.25',fc='white',ec=cols[k]))
        ax[1].annotate('',xy=((i+1)*0.55-0.17,y) if i<len(cc)-1 else (0.17,y-0.22),xytext=(i*0.55+0.17,y) if i<len(cc)-1 else (i*0.55,y-0.22),
                       arrowprops=dict(arrowstyle='-|>',color=cols[k],lw=1.2,connectionstyle='arc3,rad=0' if i<len(cc)-1 else 'arc3,rad=-0.25'))
    ax[1].text(len(cc)*0.55+0.2,y,f'length {len(cc)}',va='center',fontsize=9,color=cols[k])
ax[1].set_title('The cycles of the product XY: lengths '+', '.join(str(len(cc)) for cc in sorted(cyc,key=len,reverse=True)),fontsize=10)
fig.tight_layout(); fig.savefig(OUT+'fig_paired.png'); plt.close(fig)
print('XY cycles', [[LL[v] for v in cc] for cc in cyc], 'X', [LL[v] for v in Xp], 'Y', [LL[v] for v in Yp])
# check: X maps each cycle to another of the same length
for cc in cyc:
    img={Xp[v] for v in cc}; mate=[d for d in cyc if set(d)==img]; assert mate and len(mate[0])==len(cc) and mate[0]!=cc

# 5. random permutations of 26
D=np.load('random26.npz'); fp,nc=D['fp'],D['nc']
fig,ax=plt.subplots(1,2,figsize=(11.5,3.6))
k=np.arange(7); ax[0].bar(k-0.2,[np.mean(fp==x) for x in k],0.4,color=C1,label='random permutations of 26 letters (200,000)')
ax[0].bar(k+0.2,poisson.pmf(k,1),0.4,color=GR,label='Poisson with mean 1')
ax[0].set_xlabel('number of fixed points'); ax[0].set_ylabel('probability'); ax[0].legend(fontsize=8)
ax[0].set_title(f'No fixed point: {np.mean(fp==0):.3f}, close to 1/e = 0.368',fontsize=10)
ns=np.arange(1,16); der=[sum((-1)**j/math.factorial(j) for j in range(m+1)) for m in ns]
ax[1].plot(ns,der,'o-',color=C2); ax[1].axhline(1/math.e,color=GR,ls='--'); ax[1].text(10,1/math.e+0.02,'1/e',color='#555')
ax[1].set_xlabel('n'); ax[1].set_ylabel('fraction of permutations with no fixed point'); ax[1].set_ylim(0,0.6)
ax[1].set_title('Derangements: the limit is reached by n ≈ 6',fontsize=10)
fig.tight_layout(); fig.savefig(OUT+'fig_random.png'); plt.close(fig)
print('done')
