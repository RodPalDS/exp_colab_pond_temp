import pandas as pd, numpy as np, matplotlib.pyplot as plt
from scipy.stats import spearmanr
U='/mnt/user-data/uploads/DMEyF/Segunda_competencia/exp/7001_eda_ponderacion/'
tr=pd.read_csv(U+'B14_transferencia.csv',index_col=0)
o=[]
for me in sorted(tr.mes_eval.unique()):
    s=tr[tr.mes_eval==me]
    if len(s)<10: continue
    o.append((me,spearmanr(s.gan_norm,s.distancia).statistic))
o=pd.DataFrame(o,columns=['mes','r'])
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11})
fig,ax=plt.subplots(figsize=(12.5,5.8),dpi=150); fig.patch.set_facecolor('white')
x=np.arange(len(o)); c=['#f47230' if v>0 else '#257de0' for v in o.r]
ax.bar(x,o.r,width=.7,color=c,zorder=2)
ax.axhline(0,color='#191919',lw=1,zorder=3)
for s in ['top','right','left','bottom']: ax.spines[s].set_visible(False)
ax.tick_params(colors='#666666',length=0); ax.yaxis.grid(True,color='#eeeeee',zorder=0)
ax.set_xticks(x); ax.set_xticklabels([f"{str(m)[4:]}/{str(m)[2:4]}" for m in o.mes],rotation=90,fontsize=9.5)
ax.set_ylim(-1.05,.75); ax.set_ylabel('Correlación entre antigüedad del mes de entrenamiento\ny ganancia que logra',color='#666666',fontsize=10)
ax.text(0.2,0.48,'Gana lo reciente: 18 de 19 meses',ha='left',fontsize=11,color='#1a5fa8')
i=len(o)-1
ax.annotate('202106: +0,38\nel único mes donde\ngana lo viejo',(i,o.r.iloc[i]),xytext=(i-1.1,0.62),ha='center',fontsize=10.5,color='#b8500f',
            arrowprops=dict(arrowstyle='-',color='#999999',lw=.9))
fig.suptitle('El mes en que se mide decide quién gana',x=0.055,ha='left',fontsize=16,fontweight='bold',color='#191919')
ax.set_title('Modelos entrenados con un solo mes, evaluados en cada mes posterior. Barra hacia abajo: los meses recientes rinden más.',
             loc='left',fontsize=10,color='#666666',pad=12)
plt.tight_layout(rect=(0,0,1,.95)); plt.savefig('/mnt/user-data/outputs/202106_excepcion.png',bbox_inches='tight')
print(o.round(3).to_string(index=False))
