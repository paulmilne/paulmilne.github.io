"""GEB Part 3 figures: Hofstadter's figure-figure sequence as figure and ground."""
import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150,'legend.frameon':False})
C1,C2,GR='#1f5fa8','#d9622b','#888888'
out='../../geb/figure-and-ground/'

def figure_figure(nmax):
    R,S=[1],[2]; used={1,2}
    while R[-1]<nmax:
        R.append(R[-1]+S[-1]); used.add(R[-1])
        s=S[-1]+1
        while s in used: s+=1
        S.append(s); used.add(s)
    return [r for r in R if r<=nmax]

R=figure_figure(10**6); Rs=set(R)
# F1: the number line 1..400 as a 20 x 20 grid, figure dark, ground light
N=400; cols=20
fig,ax=plt.subplots(figsize=(8.2,8.2))
for k in range(1,N+1):
    r,c=divmod(k-1,cols)
    fig_=k in Rs
    ax.add_patch(plt.Rectangle((c,-r),0.94,0.94,color=C1 if fig_ else '#e6edf6'))
    ax.text(c+.47,-r+.47,str(k),ha='center',va='center',fontsize=6.3,color='white' if fig_ else '#5b6b7d')
ax.set_xlim(-.2,cols+.1); ax.set_ylim(-N//cols+.8,1.1); ax.axis('off'); ax.set_aspect('equal')
ax.set_title('1 to 400: the figure-figure sequence R (dark) and its ground S (light)',loc='left',fontsize=10.5)
fig.tight_layout(); fig.savefig(out+'fig_grid.png',bbox_inches='tight'); plt.close(fig)

# F2: growth of R(n) against n^2/2, and the gaps S(n) - n
n=np.arange(1,len(R)+1); Ra=np.array(R)
S=np.diff(Ra)
fig,(a1,a2)=plt.subplots(1,2,figsize=(10,3.8))
m=60
a1.plot(n[:m],Ra[:m],'o',ms=3.5,color=C1,label='R(n)')
a1.plot(n[:m],n[:m]**2/2,color=C2,lw=1.2,ls='--',label='n²/2')
a1.plot(n[:m],n[:m]**2/2+(2*np.sqrt(2)/3)*n[:m]**1.5,color=C2,lw=1.5,label='n²/2 + (2√2/3) n^{3/2}')
a1.set_xlabel('n'); a1.set_ylabel('R(n)'); a1.legend(); a1.grid(alpha=.25)
a1.set_title('The figure grows like n²/2, plus a correction',loc='left',fontsize=10.5)
k=np.arange(1,len(S)+1)
a2.plot(k,S-k,color=C1,lw=1)
a2.plot(k,np.sqrt(2*k),color=C2,lw=1.5,label='√(2n)')
a2.set_xlabel('n'); a2.set_ylabel('S(n) − n'); a2.legend(); a2.grid(alpha=.25)
a2.set_title('The ground: S(n) runs ahead of n by about √(2n)',loc='left',fontsize=10.5)
fig.tight_layout(); fig.savefig(out+'fig_growth.png',bbox_inches='tight'); plt.close(fig)
print(R[:15], list(S[:15]), len(R))
