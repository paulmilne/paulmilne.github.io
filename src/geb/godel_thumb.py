"""Thumbnail for GEB Part 6: a string and its codons."""
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
s='~∃a:(a·a)=SS0'; codes=[223,333,262,636,362,262,236,262,323,111,123,123,666]
fig,ax=plt.subplots(figsize=(7,2.6),dpi=150); ax.axis('off'); ax.set_xlim(0,len(s)); ax.set_ylim(0,2.6)
for i,(c,k) in enumerate(zip(s,codes)):
    ax.add_patch(plt.Rectangle((i+.06,1.2),.88,1.1,fc='white',ec='#c7d0db'))
    ax.text(i+.5,1.95,c,ha='center',va='center',fontsize=17,family='DejaVu Sans Mono')
    ax.text(i+.5,1.45,str(k),ha='center',va='center',fontsize=8.5,color='#1f5fa8')
ax.text(0,.55,'223,333,262,636,362,262,236,262,323,111,123,123,666',fontsize=10.5,family='DejaVu Sans Mono',color='#1f5fa8')
fig.savefig('../../geb/godel-numbering/thumbnail.png',bbox_inches='tight',facecolor='white'); print('ok')
