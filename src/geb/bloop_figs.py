"""GEB Part 7 figure: stopping times of the FlooP program WONDROUS? (the Collatz map) for N up to 10,000."""
import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150,'legend.frameon':False})
C1,C2,GR='#1f5fa8','#d9622b','#888888'
N=10000
def steps(n):
    s=0
    while n!=1:
        n = n//2 if n%2==0 else 3*n+1; s+=1
    return s
st=np.array([steps(n) for n in range(1,N+1)])
fig,ax=plt.subplots(figsize=(9,3.8))
ax.scatter(np.arange(1,N+1),st,s=1.2,color=C1,alpha=.6,lw=0)
ax.scatter([27],[st[26]],s=30,color=C2,zorder=3); ax.annotate('N = 27: 111 passes',(27,st[26]),xytext=(600,st[26]+60),fontsize=9,color=C2,arrowprops=dict(arrowstyle='->',color=C2,lw=.8))
i=int(np.argmax(st)); ax.annotate(f'N = {i+1}: {st[i]} passes',(i+1,st[i]),xytext=(i+1-4200,st[i]+5),fontsize=9,color=C2,arrowprops=dict(arrowstyle='->',color=C2,lw=.8))
ax.set_xlabel('N'); ax.set_ylabel('passes through the MU-LOOP'); ax.grid(alpha=.25)
ax.set_title('How long WONDROUS? runs before it stops, for N up to 10,000',loc='left',fontsize=10.5)
fig.tight_layout(); fig.savefig('../../geb/bloop-floop/fig_wondrous.png',bbox_inches='tight')
import shutil; shutil.copy('../../geb/bloop-floop/fig_wondrous.png','../../geb/bloop-floop/thumbnail.png')
print(i+1,st[i])
