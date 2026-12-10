"""Figures for 'Escape and Evasion in a Maze'."""
import json, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150,'axes.grid':True,'grid.alpha':.25,'legend.frameon':False})
C1,C2,C3,GR,BR,PU='#1f5fa8','#d9622b','#2a9d6f','#888888','#b08d3c','#7b4fa3'
OUT='../../intelligence/escape-maze/'; R=json.load(open('maze_results.json'))
def save(fig,p): fig.tight_layout(); fig.savefig(p); plt.close(fig)

# 1. getting out
ex=R['exit']; methods=['shortest path (with a map)',"Trémaux's method",'wall follower','random walk']; cols=[C3,C1,BR,GR]
fig,ax=plt.subplots(figsize=(8.6,4)); x=np.arange(2); w=0.2
for i,(m,c) in enumerate(zip(methods,cols)):
    ax.bar(x+(i-1.5)*w,[ex['perfect'][m]['median'],ex['braided'][m]['median']],w,color=c,label=m)
ax.set_yscale('log'); ax.set_xticks(x); ax.set_xticklabels(['perfect mazes (no loops)',f"braided mazes (wall follower stuck in {ex['braided']['wall_fail']:.0%})"])
ax.set_ylabel('steps to the exit (median, log scale)'); ax.legend(fontsize=8.5,ncol=2,loc='upper right'); ax.grid(axis='x',visible=False)
ax.set_title('Getting out of 300 random 15 × 15 mazes from the centre',fontsize=10)
save(fig,OUT+'fig_exit.png')

# 2. the arcade-style maze and the two optimal hunters' starting cells
mz=R['maze']; W,H=mz['W'],mz['H']; fig,ax=plt.subplots(figsize=(5.6,5.6))
open_e=set(tuple(map(tuple,e)) for e in mz['edges'])
def has(a,b): return ((a,b) in open_e) or ((b,a) in open_e)
for x in range(W):
    for y in range(H):
        for dx,dy in ((1,0),(0,1)):
            b=(x+dx,y+dy)
            if b[0]<W and b[1]<H and not has((x,y),b):
                if dx: ax.plot([x+.5,x+.5],[y-.5,y+.5],color='#1b2a4a',lw=2.2)
                else: ax.plot([x-.5,x+.5],[y+.5,y+.5],color='#1b2a4a',lw=2.2)
for x0,x1,y0,y1 in ((-.5,W-.5,-.5,-.5),(-.5,W-.5,H-.5,H-.5)): ax.plot([x0,x1],[y0,y1],color='#1b2a4a',lw=2.2)
for xx in (-.5,W-.5):
    for y in range(H):
        if not has((0,y),(W-1,y)): ax.plot([xx,xx],[y-.5,y+.5],color='#1b2a4a',lw=2.2)
for (cx,cy) in R['cops']['2']['start']: ax.add_patch(plt.Rectangle((cx-.35,cy-.35),.7,.7,color=C2))
ax.set_xlim(-1,W); ax.set_ylim(H,-1); ax.set_aspect('equal'); ax.axis('off')
ax.set_title(f"An arcade-style maze: no dead ends, one wrap-around tunnel.\nTwo hunters starting on the orange squares catch anyone within {R['cops']['2']['moves']} moves.",fontsize=9.5)
save(fig,OUT+'fig_maze.png')

# 3. survival against four teams
gm=R['games']; fig,ax=plt.subplots(figsize=(7.8,4.2)); tt=np.arange(0,1501,10)
for (k,v),c,ls in zip(gm.items(),[GR,GR,C2,C2],['-','--','-','--']):
    L=np.array(v['L']); ax.plot(tt,[(L>t).mean() for t in tt],color=c,ls=ls,lw=2,label=f"{k} (pursuers' mean spacing {v['spread']:.1f})")
ax.set_xlabel('steps survived'); ax.set_ylabel('share of games still running'); ax.set_ylim(0,1.02); ax.legend(fontsize=8.3)
ax.set_title('Four different rules hunt far better than four copies of the obvious one',fontsize=10)
save(fig,OUT+'fig_teams.png')

# 4. knowing the rules
kn=R['knowledge']; fig,ax=plt.subplots(figsize=(7.2,3.9)); vs=['2','4','99']; x=np.arange(3); w=0.36
ax.bar(x-w/2,[kn[f'naive|{v}']['mean'] for v in vs],w,color=GR,label='evader assumes every pursuer heads straight for him')
ax.bar(x+w/2,[kn[f'rules|{v}']['mean'] for v in vs],w,color=C1,label="evader knows the pursuers' targeting rules")
ax.set_xticks(x); ax.set_xticklabels(['sees 2 cells','sees 4 cells','sees the whole maze']); ax.set_ylabel('mean steps survived (cap 1,500)')
ax.legend(fontsize=8.3,loc='upper left'); ax.grid(axis='x',visible=False); ax.set_title('Against deterministic pursuers, knowing the rules matters more than seeing them',fontsize=10)
save(fig,OUT+'fig_knowledge.png')
print('ok')
