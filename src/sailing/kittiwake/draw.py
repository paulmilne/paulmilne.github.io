import json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
plt.rcParams['font.family']='Inter'
g=json.load(open('sailplan.json'))
hull=[[0,0.66],[0.08,0.2],[0.4,-0.17],[1.2,-0.24],[2.6,-0.24],[3.7,-0.17],[4.2,0.0],[4.34,0.1],[4.34,0.52],[2.6,0.50],[1.2,0.55]]
fig,ax=plt.subplots(figsize=(8,6),dpi=150)
ax.axhspan(-1.2,0,color='#dbe9f4');ax.axhline(0,color='#5b8db8',lw=.8)
ax.fill(*zip(*hull),color='#f4efe4',ec='#3b3b3b',lw=1.2)
for y in [0.08,0.22,0.36]: ax.plot([0.15,4.3],[y+.1,y+.02],color='#3b3b3b',lw=.4,alpha=.5)
ax.fill([1.6,2.25,2.15,1.7],[-.2,-.2,-.92,-.85],color='#888',ec='#333',lw=.8)
ax.fill([4.34,4.62,4.55,4.34],[0.3,0.3,-0.5,-0.4],color='#a0703a',ec='#333',lw=.8)
m=g['mast'];ax.plot([m[0],m[0]],[m[1],m[2]],color='#8a5a2b',lw=3)
m=g['mizzenmast'];ax.plot([m[0],m[0]],[m[1],m[2]],color='#8a5a2b',lw=2.4)
ax.plot([-1.06,0.1],[0.66,0.66],color='#8a5a2b',lw=2.4);m=g['sails']['mizzen']['poly'];ax.plot([m[0][0],m[2][0]],[m[0][1],m[2][1]],color='#8a5a2b',lw=1.6);ax.plot([4.34,5.34],[0.5,0.55],color='#8a5a2b',lw=2)
col={'main':'#f3e3c3','mizzen':'#f3e3c3','staysail':'#efd9b0','jib':'#efd9b0','flying jib':'#ead2a4','topsail':'#f6ead4'}
for k,v in g['sails'].items():
    p=v['poly'];ax.fill(*zip(*p),color=col[k],ec='#7a5a30',lw=1,alpha=.95)
    ax.text(*v['ce'],k,ha='center',va='center',fontsize=7)
p=g['sails']['main']['poly'];ax.plot([p[1][0],p[2][0]],[p[1][1],p[2][1]],color='#8a5a2b',lw=2);ax.plot([p[0][0],p[3][0]],[p[0][1],p[3][1]],color='#8a5a2b',lw=2)
ax.set_aspect('equal');ax.set_xlim(-1.4,5.7);ax.set_ylim(-1.1,5.5);ax.axis('off')
fig.savefig('check.png',bbox_inches='tight')
