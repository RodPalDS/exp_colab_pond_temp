import pickle, pandas as pd, numpy as np, matplotlib.pyplot as plt
res,ind=pickle.load(open('res.pkl','rb'))
tb=res['S_ref202106_imp'][0]
n=len(tb); lin=1+4*np.arange(n)/(n-1)
lab=[f"{str(m)[4:]}/{str(m)[2:4]}" for m in tb.foto_mes]
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11})
fig,ax=plt.subplots(figsize=(13,6.2),dpi=150); fig.patch.set_facecolor('white')
x=np.arange(n)
ax.bar(x,tb.peso_1a5,width=0.72,color='#257de0',label='Similitud S (peso 1 a 5)',zorder=2)
ax.plot(x,lin,color='#f47230',lw=2,ls=(0,(4,3)),label='Recencia lineal (peso 1 a 5)',zorder=3)
for s in ['top','right','left']: ax.spines[s].set_visible(False)
ax.spines['bottom'].set_color('#cccccc'); ax.tick_params(colors='#666666',length=0)
ax.yaxis.grid(True,color='#eeeeee',zorder=0); ax.set_ylim(0,5.9)
ax.set_xticks(x); ax.set_xticklabels(lab,rotation=90,fontsize=9.5)
ax.set_ylabel('Peso del mes (antes de normalizar a promedio 1)',color='#666666')
def nota(i,txt,dy=0.35):
    ax.annotate(txt,(i,tb.peso_1a5.iloc[i]),xytext=(i,tb.peso_1a5.iloc[i]+dy),ha='center',fontsize=9.5,color='#191919',
                arrowprops=dict(arrowstyle='-',color='#999999',lw=0.8))
idx=lambda m: int(np.where(tb.foto_mes==m)[0][0])
nota(idx(202006),'06/20 roto:\n21 variables en cero',1.4)
nota(idx(201912),'12/19: aguinaldo,\ncomo 06/21',0.45)
nota(idx(201906),'06/19: aguinaldo,\nsube sobre sus vecinos',1.2)
nota(idx(202104),'04/21: el más\nparecido',0.3)
ax.legend(loc='upper left',frameon=False,fontsize=10.5)
fig.suptitle('Experimento S: qué meses se parecen más a 202106 (mes a predecir)',x=0.06,ha='left',fontsize=15,fontweight='bold',color='#191919')
ax.set_title('Distancia de percentiles, ceros y faltantes por variable, montos deflactados, ponderada por importancia en el modelo.  Correlación de Spearman con la fecha: 0,81',
             loc='left',fontsize=10,color='#666666',pad=10)
plt.tight_layout(rect=(0,0,1,0.95)); plt.savefig('pesos_S.png',bbox_inches='tight')
