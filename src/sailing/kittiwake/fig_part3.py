import json, sys, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, numpy as np
plt.rcParams.update({'font.family':'Inter','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.25})
D=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'kittiwake3.json'))
C={'Kittiwake 14':'#b03a2e','Wayfarer':'#888888','Drascombe Longboat':'#1f5fa8','GP14':'#888888','Wanderer':'#888888','Mirror':'#888888'}
# --- resistance
fig,(a1,a2)=plt.subplots(1,2,figsize=(11,4.4),dpi=150)
r=np.array(D['resistance']['Kittiwake 14']); v=r[:,0]
a1.fill_between(v,0,r[:,2],color='#c9a227',alpha=.55,label='friction (skin and foils)')
a1.fill_between(v,r[:,2],r[:,2]+r[:,1],color='#b03a2e',alpha=.55,label='wave-making')
hs=D['boats']['Kittiwake 14']['hull_speed_kn']; a1.axvline(hs,color='#333',ls='--',lw=1); a1.text(hs+.05,330,f'"hull speed"\n{hs:.1f} kn',fontsize=8.5)
a1.set_xlim(0,6.5);a1.set_ylim(0,420);a1.set_xlabel('boat speed, knots');a1.set_ylabel('resistance, N (upright, 470 kg)')
a1.legend(frameon=False,loc='upper left');a1.set_title('Kittiwake 14: where the resistance comes from',loc='left',fontsize=11)
for n in ['Kittiwake 14','Wayfarer','Drascombe Longboat']:
    r=np.array(D['resistance'][n]); b=D['boats'][n]; W=b['mass']*9.81
    sl=r[:,0]/np.sqrt(b['lwl']/0.3048)
    a2.plot(sl,1000*r[:,1]/W,color=C[n],lw=2,label=f"{n} ({b['mass']:.0f} kg with crew, LWL {b['lwl']:.2f} m)")
a2.axvline(1.34,color='#333',ls='--',lw=1);a2.text(1.36,50,'1.34',fontsize=8.5)
a2.set_xlim(0,2.0);a2.set_ylim(0,130);a2.set_xlabel('speed ÷ √(waterline length in feet)');a2.set_ylabel('wave resistance ÷ weight, N per kN')
a2.legend(frameon=False,loc='upper left',fontsize=8.5);a2.set_title('The wall comes at the same relative speed',loc='left',fontsize=11)
fig.tight_layout();fig.savefig('fig_resist.png',bbox_inches='tight')
# --- PN
fig,(a1,a2)=plt.subplots(1,2,figsize=(11,4.4),dpi=150,gridspec_kw={'width_ratios':[1,1.15]})
for n,pn in D['pn'].items():
    a1.scatter(pn,D['pn_pred'][n],color='#1f5fa8' if 'Drascombe' in n else '#555',s=40,zorder=3)
    a1.annotate(n,(pn,D['pn_pred'][n]),xytext=(6,-3),textcoords='offset points',fontsize=8.5)
x=np.array([1080,1420]);a1.plot(x,x,color='#999',lw=1,ls=':');a1.fill_between(x,x*(1-D['rms_pct']/100),x*(1+D['rms_pct']/100),color='#999',alpha=.12)
kw=D['pn_pred']['Kittiwake 14'];a1.axhline(kw,color='#b03a2e',lw=1.5);a1.text(1085,kw+6,f'Kittiwake 14: model gives {kw}',color='#b03a2e',fontsize=9,fontweight='bold')
a1.set_xlim(1080,1420);a1.set_ylim(1080,1440);a1.set_xlabel('RYA Portsmouth Number 2026');a1.set_ylabel('model (one scale factor fitted)')
a1.set_title(f"Model against the RYA list (rms error {D['rms_pct']:.1f}%)",loc='left',fontsize=11)
S=sorted(D['sensitivity'],key=lambda r:r[1]); y=np.arange(len(S))
a2.barh(y,[s[1]-kw for s in S],left=kw,color=['#2a9d6f' if s[1]<kw else '#b03a2e' for s in S],height=.6)
a2.set_yticks(y,[s[0] for s in S],fontsize=8.5);a2.axvline(kw,color='#333',lw=1);a2.grid(axis='y',visible=False)
for i,s in enumerate(S): a2.text(s[1]+(3 if s[1]>=kw else -3),i,str(s[1]),va='center',ha='left' if s[1]>=kw else 'right',fontsize=8.5)
a2.set_xlim(kw-60,kw+60);a2.set_xlabel('estimated Portsmouth Number');a2.set_title('What the guesses are worth',loc='left',fontsize=11)
fig.tight_layout();fig.savefig('fig_pn.png',bbox_inches='tight')
# --- compact polar data for the page
K=D['keys']; keep=['twa','v','heel','leeway','reef','flat','rr','rv','rapp','ri','rm_hull','rm_crew','fn']
P={}
for n in ['Kittiwake 14','Wayfarer','Drascombe Longboat']:
    P[n]={s:[[round(dict(zip(K,r))[k],3) for k in keep] for r in D['polar'][n][s]] for s in D['polar'][n]}
json.dump(dict(keys=keep,tws=D['tws'],polar=P,boats={n:D['boats'][n] for n in P},vmg={n:D['vmg'][n] for n in P}),open('polar3.json','w'),separators=(',',':'))
print(len(open('polar3.json').read()))
