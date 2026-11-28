import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, numpy as np
plt.rcParams.update({'font.family':'Inter','font.size':10,'axes.spines.top':False,'axes.spines.right':False})
def area(p): return 0.5*abs(sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p))))
def cen(p):
    a=cx=cy=0
    for i in range(len(p)):
        x0,y0=p[i];x1,y1=p[(i+1)%len(p)];c=x0*y1-x1*y0;a+=c;cx+=(x0+x1)*c;cy+=(y0+y1)*c
    a/=2;return cx/(6*a),cy/(6*a)
G=[[1.5,0.95],[1.497,3.667],[3.295,5.05],[4.0,1.0]]; A=area(G)
h=2*A/2.5; B=[[1.5,0.95],[1.5,0.95+h],[4.0,1.0]]
zclr=-0.24
out={}
for n,p in [("gaff",G),("bermudan",B)]:
    span=max(y for x,y in p)-0.95; AR=span**2/A; ARe=1.6*AR; c=cen(p)
    out[n]=dict(A=A,span=span,AR=AR,ARe=ARe,ce=c,arm=c[1]-zclr,top=max(y for x,y in p))
    print(n,{k:(round(v,2) if not isinstance(v,tuple) else tuple(round(u,2) for u in v)) for k,v in out[n].items()})
CL=np.linspace(0.3,1.6,200); e=0.9; CD0={'gaff':0.045,'bermudan':0.035}
fig,(a1,a2)=plt.subplots(1,2,figsize=(11,4.8),dpi=150,gridspec_kw={'width_ratios':[1.2,1]})
col={'gaff':'#b03a2e','bermudan':'#1f5fa8'}
for n in ['gaff','bermudan']:
    CD=CD0[n]+CL**2/(np.pi*e*out[n]['ARe']); eps=np.degrees(np.arctan(CD/CL)); i=eps.argmin()
    a1.plot(CL,eps,color=col[n],lw=2,label=f"{n.capitalize()} main (effective aspect ratio {out[n]['ARe']:.1f})")
    a1.plot(CL[i],eps[i],'o',color=col[n]); a1.annotate(f"best {eps[i]:.1f}° at $C_L$ {CL[i]:.2f}",(CL[i],eps[i]),xytext=(0,-16),textcoords='offset points',ha='center',color=col[n],fontsize=9)
    out[n]['epsmin']=eps[i]; out[n]['eps11']=np.interp(1.1,CL,eps)
a1.set_xlabel("lift coefficient $C_L$ (how hard the sail is working)");a1.set_ylabel("aerodynamic drag angle, degrees")
a1.set_ylim(0,22);a1.legend(loc='upper left',frameon=False);a1.grid(alpha=.25)
a1.set_title("Drag angle: smaller means it can point higher",loc='left',fontsize=11)
for n,p in [("bermudan",B),("gaff",G)]:
    a2.fill(*zip(*p),color=col[n],alpha=.18 if n=='bermudan' else .3,ec=col[n],lw=1.5)
    c=out[n]['ce'];a2.plot(*c,'o',color=col[n],ms=7);a2.annotate(f"CE {c[1]:.2f} m",c,xytext=(8,0),textcoords='offset points',color=col[n],va='center',fontsize=9)
a2.plot([1.45,1.45],[0.3,out['bermudan']['top']+0.1],color='#1f5fa8',lw=2,alpha=.6);a2.plot([1.45,1.45],[0.3,5.22],color='#8a5a2b',lw=3)
a2.axhline(0,color='#5b8db8',lw=1);a2.text(4.3,0.1,"waterline",color='#5b8db8',fontsize=8,ha='right')
a2.text(2.9,4.7,"gaff main",color=col['gaff'],fontsize=9.5,fontweight='bold');a2.text(1.62,6.4,f"Bermudan main,\nsame area and boom\n(mast {out['bermudan']['top']:.1f} m above water)",color=col['bermudan'],fontsize=9)
a2.set_aspect('equal');a2.set_xlim(0.8,4.8);a2.set_ylim(-0.2,7.4);a2.axis('off')
a2.set_title(f"Same {A:.1f} m², different shape",loc='left',fontsize=11)
fig.tight_layout();fig.savefig('fig_gaff.png',bbox_inches='tight')
import json;json.dump({k:{kk:(list(vv) if isinstance(vv,tuple) else float(vv)) for kk,vv in v.items()} for k,v in out.items()},open('gaff.json','w'),indent=1)
print({n:(round(out[n]['epsmin'],2),round(out[n]['eps11'],2)) for n in out})
