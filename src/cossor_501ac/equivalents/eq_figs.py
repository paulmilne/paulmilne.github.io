import numpy as np, csv, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150})
B,O,R,G='#1d4e89','#b07d00','#c1121f','#2a7a2a'
def load(f):
    r=list(csv.reader(open(f))); h=r[0]; return h,np.array(r[1:],float)
def col(h,d,n): return d[:,h.index(n)]
# rectifier
fig,ax=plt.subplots(figsize=(7.5,3.2))
for n,lab,c in [('ideal','ideal diodes',O),('ideal_r','ideal diodes + 200 Ω',G),('child','Child-law 7Y4',B)]:
    h,d=load(f'out_rect_{n}.csv'); t=col(h,d,'time'); v=col(h,d,'v(raw)'); m=t>=t[-1]-0.04
    ax.plot((t[m]-t[m][0])*1e3,v[m],color=c,lw=1.5,label=lab)
ax.set_xlabel('time (ms)'); ax.set_ylabel('raw HT on C31 (V)'); ax.legend(frameon=False,ncol=3,loc='lower center',bbox_to_anchor=(0.5,1.0),fontsize=9); fig.tight_layout(); fig.savefig('fig/eq_rectifier.png')
# detector
h,d=load('out_detector.csv'); t=col(h,d,'time'); fn=col(h,d,'v(fn)'); dn=col(h,d,'v(dn)')
fig,ax=plt.subplots(figsize=(7.5,3.2))
env=5*(1+0.3*np.sin(2*np.pi*1000*t))
ax.fill_between(t*1e3,-env,env,color='#ccc',alpha=0.6,label='470 kc/s IF from L13 (envelope)')
ax.plot(t*1e3,dn,color=B,lw=1.6,label='detected output across R9')
ax.axhline(0,color='#999',lw=0.6); ax.set_xlabel('time (ms)'); ax.set_ylabel('volts'); ax.legend(frameon=False,loc='lower center',bbox_to_anchor=(0.5,1.0),ncol=2,fontsize=9)
fig.tight_layout(); fig.savefig('fig/eq_detector.png')
# triode
fig,ax=plt.subplots(figsize=(7.5,3.0))
for k,lab,c,ls in [('triode_full','Koren 7C6 model',B,'-'),('triode_ideal','μ·v$_{gk}$ + r$_a$ (Thévenin)',R,'--')]:
    h,d=load(f'out_{k}.csv'); ax.semilogx(col(h,d,'frequency'),col(h,d,'v(o)'),color=c,ls=ls,lw=1.8,label=lab)
ax.set_xlabel('frequency (Hz)'); ax.set_ylabel('gain (V/V)'); ax.legend(frameon=False); fig.tight_layout(); fig.savefig('fig/eq_triode.png')
# IF
fig,ax=plt.subplots(figsize=(7.5,3.0))
for k,lab,c,ls in [('if_full','Koren 7B7 model',B,'-'),('if_ideal','g$_m$·v$_g$ $\\parallel$ r$_a$ (Norton)',R,'--')]:
    h,d=load(f'out_{k}.csv'); ax.plot(col(h,d,'frequency')/1e3,col(h,d,'v(a)'),color=c,ls=ls,lw=1.8,label=lab)
ax.set_xlabel('frequency (kc/s)'); ax.set_ylabel('gain, grid to anode'); ax.legend(frameon=False); fig.tight_layout(); fig.savefig('fig/eq_if.png')
# oscillator
fig,axs=plt.subplots(2,1,figsize=(7.5,5.0),sharex=True)
for k,lab,c in [('osc_linear','linear g$_m$ source only',O),('osc_diode','piecewise-linear valve + ideal grid diode',R),('osc_full','Koren 7S7 triode',B)]:
    h,d=load(f'out_{k}.csv'); t=col(h,d,'time')*1e6; tt=col(h,d,'v(t)'); g=col(h,d,'v(g)')
    tu=np.arange(t[0],t[-1],0.01); vu=np.interp(tu,t,tt); w=100
    env=np.array([np.abs(vu[max(0,i-w):i+1]).max() for i in range(0,len(vu),20)]); te=tu[::20]
    axs[0].semilogy(te,np.maximum(env,1e-3),color=c,lw=1.6,label=lab)
    if k!='osc_linear':
        # running mean of grid voltage over one cycle
        tu=np.arange(t[0],t[-1],0.01); gu=np.interp(tu,t,g); w=100; gm=np.convolve(gu,np.ones(w)/w,mode='same'); axs[1].plot(tu[w:-w],gm[w:-w],color=c,lw=1.6,label=lab)
axs[0].set_ylim(5e-3,1e3); axs[0].set_ylabel('tank amplitude (V peak)'); axs[0].legend(frameon=False,fontsize=8,loc='upper left')
axs[1].set_ylabel('grid DC (V)'); axs[1].set_xlabel('time (µs)'); axs[1].legend(frameon=False,fontsize=8)
fig.tight_layout(); fig.savefig('fig/eq_oscillator.png')
# mixer spectrum
h,d=load('out_mixer.csv'); t=col(h,d,'time'); v=col(h,d,'v(a)'); m=t>t[-1]-100e-6
tu=np.linspace(t[m][0],t[m][-1],2**15); vu=np.interp(tu,t,v); w=np.hanning(len(vu)); F=np.abs(np.fft.rfft(vu*w))/w.sum()*2; fr=np.fft.rfftfreq(len(vu),tu[1]-tu[0])
fig,ax=plt.subplots(figsize=(7.5,3.0)); s=fr<4e6
ax.plot(fr[s]/1e3,20*np.log10(np.maximum(F[s],1e-9)/1e-3),color=B,lw=1.2)
ax.axvline(470,color=G,lw=6,alpha=0.15); ax.set_xlabel('frequency (kc/s)'); ax.set_ylabel('anode voltage (dB re 1 mV)'); ax.set_ylim(-80,45)
fig.tight_layout(); fig.savefig('fig/eq_mixer.png')
