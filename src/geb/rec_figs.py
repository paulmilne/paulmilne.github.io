"""GEB Part 4 figures: Hofstadter's recursive sequences."""
import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150,'legend.frameon':False})
C1,C2,C3,GR,PU='#1f5fa8','#d9622b','#2a9d6f','#888888','#7b4fa8'
out='../../geb/recursion/'
N=100000
G=np.zeros(N+1,int); H=np.zeros(N+1,int); F=np.zeros(N+1,int); M=np.zeros(N+1,int); Q=np.zeros(N+1,int)
F[0]=1
for n in range(1,N+1):
    G[n]=n-G[G[n-1]]; H[n]=n-H[H[H[n-1]]]
    F[n]=n-M[F[n-1]]; M[n]=n-F[M[n-1]]
Q[1]=Q[2]=1
for n in range(3,N+1): Q[n]=Q[n-Q[n-1]]+Q[n-Q[n-2]]
phi=(1+5**.5)/2
assert all(G[n]==int((n+1)/phi) for n in range(N+1))
n=np.arange(N+1)
fig,axs=plt.subplots(1,2,figsize=(10.5,4))
a=axs[0]; m=60
a.step(n[:m],G[:m],where='post',color=C1,label='G(n) = n − G(G(n−1))')
a.step(n[:m],H[:m],where='post',color=C2,label='H(n) = n − H(H(H(n−1)))')
a.step(n[:m],F[:m],where='post',color=C3,lw=1,label='F(n), female')
a.step(n[:m],M[:m],where='post',color=PU,lw=1,ls='--',label='M(n), male')
a.plot(n[:m],n[:m]/phi,color=GR,lw=.8,ls=':')
a.set_xlabel('n'); a.legend(fontsize=8.5); a.grid(alpha=.25)
a.set_title('Tame recursions: each grows at a fixed rate',loc='left',fontsize=10.5)
a=axs[1]; k=np.arange(1,N+1)
a.plot(k,Q[1:]-k/2,color=C1,lw=.3)
a.axhline(0,color=GR,lw=.8)
a.set_xscale('log'); a.set_xlabel('n (log scale)'); a.set_ylabel('Q(n) − n/2'); a.grid(alpha=.25)
a.set_title('The Q sequence wanders around n/2',loc='left',fontsize=10.5)
fig.tight_layout(); fig.savefig(out+'fig_sequences.png',bbox_inches='tight'); plt.close(fig)
r=np.roots([1,0,1,-1]); r=r[np.isreal(r)].real[0]
print('G/n',G[N]/N,1/phi,'H/n',H[N]/N,r,'F/n',F[N]/N,'M/n',M[N]/N,'Qmax dev',np.max(np.abs(Q[1:]-k/2)))
print('F,M first 15',list(F[:15]),list(M[:15]),'H',list(H[:15]))
print('F!=M first n>0:', [i for i in range(1,60) if F[i]!=M[i]][:10])
