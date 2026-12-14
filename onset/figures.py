"""Static scientific figures from archived decisions, with no fitted trendlines."""
from pathlib import Path
import json,csv
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from sklearn.metrics import precision_recall_curve
ROOT=Path(__file__).resolve().parent
REP=ROOT/'replication'
ink='#17393d';muted='#50656b';green='#057365';orange='#b14d2b';blue='#405e91'
plt.rcParams.update({'font.size':11,'axes.spines.right':False,'axes.spines.top':False,
    'axes.spines.left':False,'axes.edgecolor':'#bfd2d1','axes.labelcolor':ink,'text.color':ink,
    'xtick.color':muted,'ytick.color':muted,'xtick.major.size':0,'ytick.major.size':0})
comma=FuncFormatter(lambda v,pos:('%g'%v).replace('.',','))
fmt=lambda v:f'{v:.3f}'.replace('.',',')
def replication():
    d=json.loads((REP/'results.json').read_text())
    rows=list(csv.DictReader((REP/'metrics.csv').open()))
    fig,axes=plt.subplots(1,2,figsize=(11.8,4.3),gridspec_kw={'width_ratios':[1,1.1]})
    fig.subplots_adjust(left=.07,right=.965,bottom=.2,top=.79,wspace=.31)
    labels=['Phân loại 240 cây','Phân loại 480 cây','Hồi quy biên','Hai cực đại']
    tags=['binary','binary480','margin','two_peaks']
    ax=axes[0]
    for i,(label,tag,color) in enumerate(zip(labels,tags,[blue,muted,orange,green])):
        m,lo,hi=d['models'][tag]['ap']
        y=3-i
        ax.plot([lo,hi],[y,y],lw=2.5,c=color)
        ax.scatter(m,y,c=color,s=60,zorder=4)
        ax.text(.709,y,label,ha='right',va='center')
        ax.text(.838,y,fmt(m),ha='left',va='center',weight='bold',color=color)
    ax.set(yticks=[],xticks=[.72,.76,.80,.84],xlim=(.651,.862),ylim=(-.48,3.45),xlabel='AP trung bình và khoảng 95%')
    ax.xaxis.set_major_formatter(comma)
    ax.set_axisbelow(True);ax.grid(axis='x',c='#e5ecea')
    ax.set_title('Xếp hạng trên 1.090 đợt mới',loc='left',pad=21,weight='bold')
    ax=axes[1]
    for i in range(8):
        values={r['model']:float(r['ap']) for r in rows if int(r['group'])==i}
        x1,x2=values['binary'],values['two_peaks']
        y=8-i
        ax.plot([x1,x2],[y,y],lw=2,c='#bbceca')
        ax.scatter(x1,y,color=blue,s=42,marker='s',zorder=3,label='Nhãn 0/1' if not i else None)
        ax.scatter(x2,y,color=green,s=47,zorder=3,label='Hai cực đại' if not i else None)
        ax.text(.838,y,'+'+fmt(x2-x1),ha='left',va='center',fontsize=10)
    ax.set(yticks=range(1,9),yticklabels=[f'Bộ {i}' for i in range(8,0,-1)],xlim=(.738,.855),ylim=(.4,8.62),xlabel='AP cho từng bộ học')
    ax.xaxis.set_major_formatter(comma);ax.set_axisbelow(True);ax.grid(axis='x',c='#e5ecea')
    ax.set_title('Tám lần học độc lập',loc='left',pad=21,weight='bold')
    ax.legend(loc='lower right',ncol=2,frameon=False,bbox_to_anchor=(1.05,.99),fontsize=9,handletextpad=.2,columnspacing=.7)
    fig.savefig(ROOT/'replication.png',dpi=165,bbox_inches='tight',pad_inches=.22)
    plt.close(fig)

def boundary():
    # The first trajectory with a fresh event preceded by two low decisions.
    with np.load(ROOT/'set_10_0.npz') as z:
        for seed,trace in zip(z['seeds'],z['obs']):
            D=trace[:,0]
            events=[i for i in np.flatnonzero(D>.2) if 50<i<4950 and np.max(D[i-40:i])<=.2]
            if events:break
    k=events[0];t=(k-1)//10-1
    fig,axes=plt.subplots(1,2,figsize=(11,3.65),sharey=True)
    fig.subplots_adjust(left=.08,right=.98,wspace=.09,bottom=.21,top=.78)
    for j,ax in enumerate(axes):
        a=t+j
        times=np.arange(10*a-10,10*a+21)
        d=D[times]
        u=max(d[11:21]);v=max(d[21:31])
        ax.axvspan(0,1,color='#fff1e0');ax.axvspan(1,2,color='#e1f4ee')
        ax.axhline(.2,color=muted,lw=1,ls='--')
        ax.plot((times-10*a)/10,d,'o-',c=ink,lw=2,ms=3)
        ax.scatter((k-10*a)/10,D[k],s=56,c=green if not j else orange,zorder=3)
        ax.set_title('Đúng cửa sổ' if not j else 'Muộn một lượt',loc='left',weight='bold',pad=17)
        ax.set(xlim=(-1,2),xticks=[-1,0,1,2],xlabel='Thời gian so với lúc quyết định')
        ax.text(.61,1.026,'U = '+fmt(u),ha='center',transform=ax.transAxes,fontsize=10)
        ax.text(.88,1.026,'V = '+fmt(v),ha='center',transform=ax.transAxes,fontsize=10)
        ax.yaxis.set_major_formatter(comma);ax.grid(axis='y',c='#e5ecea',lw=.55)
        ax.text(.02,.91,f't = {a}',transform=ax.transAxes,fontsize=10,color=muted)
    axes[0].set_ylabel('Tiêu tán D')
    fig.savefig(ROOT/'example.png',dpi=165,bbox_inches='tight',pad_inches=.22)
    plt.close(fig)
    print('Example seed',seed,'time',t,'onset',k/10)
if __name__=='__main__':replication();boundary()
