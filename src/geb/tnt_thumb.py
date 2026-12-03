"""Thumbnail for GEB Part 5: a TNT derivation's last three lines."""
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,ax=plt.subplots(figsize=(6,3.4),dpi=150); ax.axis('off')
lines=[('<(0+a)=a⊃(0+Sa)=Sa>','fantasy rule'),('∀a:<(0+a)=a⊃(0+Sa)=Sa>','generalization'),('∀a:(0+a)=a','induction')]
for i,(s,w) in enumerate(lines):
    y=.78-i*.27
    ax.text(.04,y,s,fontsize=17 if i==2 else 14,family='DejaVu Sans Mono',color='#1f5fa8' if i==2 else '#333',va='center')
    ax.text(.04,y-.1,w,fontsize=9,color='#888',va='center')
fig.savefig('../../geb/typographical-number-theory/thumbnail.png',bbox_inches='tight',facecolor='white'); print('ok')
