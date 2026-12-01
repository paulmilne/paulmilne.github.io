import numpy as np, csv, json
def load(f):
    r=list(csv.reader(open(f))); h=r[0]; return h,np.array(r[1:],float)
def col(h,d,n): return d[:,h.index(n)]
R={}
for n in ['ideal','ideal_r','child']:
    h,d=load(f'out_rect_{n}.csv'); v=col(h,d,'v(raw)'); R[f'rect_{n}']=dict(mean=v.mean(),pp=np.ptp(v))
h,d=load('out_detector.csv'); t=col(h,d,'time'); dn=col(h,d,'v(dn)'); agc=col(h,d,'v(agc)')
m=t>1e-3; R['det']=dict(dn_mean=dn[m].mean(),dn_pp=np.ptp(dn[m]),agc_end=agc[-1],audio_pp_expected=2*0.3*5)
def ac(f,node,at):
    h,d=load(f); fr=col(h,d,'frequency'); g=col(h,d,node); return np.interp(at,fr,g),fr,g
for a,b in [('triode_full','triode_ideal')]:
    R['triode']={k:ac(f'out_{k}.csv','v(o)',1000)[0] for k in (a,b)}
for k in ['if_full','if_ideal']:
    g,fr,gg=ac(f'out_{k}.csv','v(a)',470e3); i=np.argmax(gg); bw=fr[gg>gg.max()/np.sqrt(2)]
    R[k]=dict(gain470=g,peak=gg.max(),fpk=fr[i],bw=bw[-1]-bw[0])
for k in ['out_full_byp','out_ideal_byp','out_full_open','out_ideal_open']:
    R[k]=ac(f'out_{k}.csv','v(o)' if 'full' in k else 'v(a)',1000)[0]
for k in ['osc_linear','osc_diode','osc_full']:
    h,d=load(f'out_{k}.csv'); t=col(h,d,'time'); g=col(h,d,'v(g)'); tt=col(h,d,'v(t)')
    m=t>t[-1]-20e-6; zc=np.where(np.diff(np.sign(tt[m]))>0)[0]; f=(len(zc)-1)/(t[m][zc[-1]]-t[m][zc[0]]) if len(zc)>2 else 0
    R[k]=dict(tank_pp_end=np.ptp(tt[m]),grid_mean_end=g[m].mean(),grid_pp_end=np.ptp(g[m]),f=f,tank_pp_20us=np.ptp(tt[(t>18e-6)&(t<22e-6)]))
h,d=load('out_mixer.csv'); t=col(h,d,'time'); v=col(h,d,'v(a)'); m=t>t[-1]-100e-6
tu=np.linspace(t[m][0],t[m][-1],2**14); vu=np.interp(tu,t,v); F=np.fft.rfft(vu*np.hanning(len(vu))); fr=np.fft.rfftfreq(len(vu),tu[1]-tu[0])
A=np.abs(F)/np.sum(np.hanning(len(vu)))*2; i=np.argmin(abs(fr-470e3)); R['mixer']=dict(if_amp=A[i-3:i+4].max(),expected=0.31e-3*1e-3*(339e3*1.5e6/(339e3+1.5e6)))
for k,v in R.items(): print(k, {a:(round(b,5) if isinstance(b,float) else b) for a,b in v.items()} if isinstance(v,dict) else v)
json.dump(R,open('eq_results.json','w'),default=float,indent=1)
