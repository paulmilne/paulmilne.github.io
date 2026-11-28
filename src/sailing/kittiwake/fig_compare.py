import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, numpy as np
plt.rcParams.update({'font.family':'Inter','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.25})
CREW=150
# name, sail area m2 (working sails, no spinnaker), boat mass kg, RYA PN 2026 or None, colour group
B=[("Kittiwake 14",12.54,320,None,'k'),("Drascombe Lugger",12.26,300,None,'t'),("Drascombe Longboat",15.97,400,1210,'t'),
   ("Salcombe Yawl",16.24,381,1105,'t'),("Wayfarer",11.61,169,1107,'d'),("Wanderer",10.7,132,1201,'d'),("GP14",12.85,133,1145,'d'),("Mirror",6.5,45.5,1364,'d')]
C={'k':'#b03a2e','t':'#1f5fa8','d':'#888888'}
fig,(a1,a2)=plt.subplots(1,2,figsize=(11,4.6),dpi=150,gridspec_kw={'width_ratios':[1.15,1]})
m=np.linspace(150,650,100)
for r in [15,20,25,30]:
    a1.plot(m,r*(m/1025)**(2/3),ls=':',color='#999',lw=.8); a1.text(645,r*(645/1025)**(2/3),f"  {r}",va='center',fontsize=8,color='#777')
a1.text(645,30*(645/1025)**(2/3)+0.6,"  sail area ÷\n  volume$^{2/3}$",fontsize=8,color='#777',va='bottom')
for n,sa,w,py,g in B:
    t=w+CREW; a1.scatter(t,sa,s=60 if g=='k' else 34,color=C[g],zorder=3)
    off={'Drascombe Lugger':(6,-12),'GP14':(6,4),'Wanderer':(6,-11),'Wayfarer':(6,4),'Mirror':(6,-3),'Salcombe Yawl':(-6,6),'Drascombe Longboat':(-6,-13),'Kittiwake 14':(6,4)}[n]
    a1.annotate(n,(t,sa),xytext=off,textcoords='offset points',fontsize=8.5,ha='right' if off[0]<0 else 'left',color=C[g],fontweight='bold' if g=='k' else None)
a1.set_xlim(150,720);a1.set_ylim(4,24)
a1.set_xlabel(f"mass sailing, kg (boat + {CREW} kg crew)");a1.set_ylabel("working sail area, m²")
a1.set_title("Sail area against weight",loc='left',fontsize=11)
R=sorted([(n,sa/((w+CREW)/1025)**(2/3),py,g) for n,sa,w,py,g in B],key=lambda x:x[1])
y=np.arange(len(R))
a2.barh(y,[r[1] for r in R],color=[C[r[3]] for r in R],height=.6)
a2.set_yticks(y,[r[0] for r in R]);a2.grid(axis='y',visible=False)
for i,r in enumerate(R): a2.text(r[1]+.5,i,f"{r[1]:.1f}"+(f"   PN {r[2]}" if r[2] else ("   no PN" if r[3]!='k' else "   no PN (Part 3)")),va='center',fontsize=8.5)
a2.set_xlim(0,44);a2.set_xlabel("sail area ÷ (displaced volume)$^{2/3}$, with crew")
a2.set_title("Power to weight",loc='left',fontsize=11)
fig.tight_layout();fig.savefig('fig_compare.png',bbox_inches='tight')
for r in R: print(r)
