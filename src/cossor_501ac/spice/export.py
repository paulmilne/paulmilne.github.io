"""Turn the ngspice outputs into the small CSVs the Part 2 post plots."""
import numpy as np, csv, sys, os
POST = sys.argv[1]
os.makedirs(POST, exist_ok=True)
def load(f):
    r=list(csv.reader(open(f))); h=r[0]; d=np.array(r[1:],float); return h,d
def col(h,d,n): return d[:,h.index(n)]
def tone(t,v,f0,nh=1):
    T=1/f0; n=int((t[-1]-t[0])/T)
    tu=np.linspace(t[-1]-n*T,t[-1],2**16,endpoint=False); vu=np.interp(tu,t,v)
    F=np.fft.rfft(vu)/len(vu)*2
    return [abs(F[n*m]) for m in range(1,nh+1)]
# 1. power and distortion
with open(f'{POST}/spice_power.csv','w') as fo:
    fo.write('vin_pk,p_out,thd,h2,h3\n')
    for a in [50,100,200,300,400,500,600,800,1000,1100,1200,1300,1400]:
        h,d=load(f'out_sig_{a:04d}.csv'); t=col(h,d,'time'); v=col(h,d,'v(sec1)')
        H=tone(t,v,1000,9); P=(H[0]/np.sqrt(2))**2/3; thd=np.sqrt(sum(x*x for x in H[1:]))/H[0]*100
        fo.write(f'{a/1000},{P:.4f},{thd:.3f},{H[1]/H[0]*100:.3f},{H[2]/H[0]*100:.3f}\n')
# 2. frequency response, dB relative to 1 kHz with feedback
hf,df=load('out_ac_fb.csv'); ref=np.interp(1000,col(hf,df,'frequency'),col(hf,df,'v(sec1)'))
with open(f'{POST}/spice_response.csv','w') as fo:
    fo.write('f,case,db\n')
    for f,lab in [('ac_fb','with feedback'),('ac_nofb','feedback removed'),('ac_c30_open','with feedback and C30 open')]:
        h,d=load(f'out_{f}.csv'); fr=col(h,d,'frequency'); g=col(h,d,'v(sec1)')
        for x,y in zip(fr,g):
            if 10<=x<=100e3: fo.write(f'{x:.2f},{lab},{20*np.log10(y/ref):.3f}\n')
# 3. ripple and hum, last 40 ms
with open(f'{POST}/spice_hum.csv','w') as fo:
    fo.write('t_ms,case,raw,rail,spk_mv\n')
    for f,lab in [('hum_buck','tapped primary (as built)'),('hum_plain','conventional primary'),('hum_c31_4u','tapped primary with C31 at 4 µF')]:
        h,d=load(f'out_{f}.csv'); t=col(h,d,'time'); m=t>=t[-1]-0.04
        tu=np.linspace(t[-1]-0.04,t[-1],600)
        raw=np.interp(tu,t,col(h,d,'v(raw)')); rail=np.interp(tu,t,col(h,d,'v(rail)')); spk=np.interp(tu,t,col(h,d,'v(sec1)'))
        spk=spk-spk.mean()
        for a,b,c,e in zip(tu,raw,rail,spk):
            fo.write(f'{(a-tu[0])*1000:.3f},{lab},{b:.3f},{c:.4f},{e*1000:.4f}\n')
# 4. summary numbers
S={}
for f in ['hum_buck','hum_plain','hum_c31_4u']:
    h,d=load(f'out_{f}.csv'); t=col(h,d,'time')
    S[f]={'raw_mean':col(h,d,'v(raw)').mean(),'raw_pp':np.ptp(col(h,d,'v(raw)')),'rail_mean':col(h,d,'v(rail)').mean(),
          'rail_pp':np.ptp(col(h,d,'v(rail)')),'hum_mv':tone(t,col(h,d,'v(sec1)'),100)[0]/np.sqrt(2)*1e3}
for f in ['op','op_meter','op_c25leak']:
    r=list(csv.reader(open(f'out_{f}.csv'))); S[f]={a:float(b) for a,b in zip(r[0],r[1])}
import json; json.dump(S,open('summary.json','w'),indent=1,default=float)
for k,v in S.items(): print(k,{a:round(b,3) for a,b in v.items() if not a.startswith('i(b') and not a.startswith('v(xv')})
