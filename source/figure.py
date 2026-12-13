from pathlib import Path
import matplotlib as mpl
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
p=Path(__file__).resolve().parent
d=pd.read_csv(p/'results.csv').query('t==0.2')
assert len(d)==6 and np.allclose(d.fallback-d.base,d.delta)
ink='#19232b'; blue='#0069a6'; ochre='#bd4a11'; teal='#007867'; light='#d4dce1'
mpl.rcParams.update({'font.family':'Liberation Sans','font.size':7,'text.color':ink,'axes.labelcolor':ink,'xtick.color':ink,'ytick.color':ink,'axes.spines.right':False,'axes.spines.top':False,'axes.linewidth':.55,'axes.edgecolor':ink,'xtick.major.width':.55,'ytick.major.width':.55,'xtick.major.size':2.6,'ytick.major.size':2.6,'pdf.fonttype':42,'svg.fonttype':'none'})
f=plt.figure(figsize=(183/25.4,78/25.4))
for x,l,title in [(0.005,'a','Synthetic cohort'),(.307,'b','Referral strategies'),(.687,'c','Fallback versus benchmark')]:
 f.text(x,.93,l,size=10,weight='bold')
 f.text(x+.032,.93,title,size=8,weight='bold')
a=f.add_axes([.025,.15,.245,.7]);a.axis('off')
a.set(xlim=(-.6,19.6),ylim=(-.7,24.6))
for y,n,label in [(14,10,'Lowest risk'),(0,100,'Highest risk')]:
 i=np.arange(200)
 a.scatter(i//10,y+9-i%10,s=19,c=np.where(i<n,ochre,light),linewidth=0)
 a.text(-.4,y+10.65,label,va='center')
 a.text(19.5,y+10.65,f'{n}/200 ({n/2:g}%)',ha='right',va='center',color=ochre,weight='bold')
f.text(.147,.052,'Unscored group',ha='center')
b=f.add_axes([.385,.185,.26,.65])
b.set(xlim=(.7,6.3),ylim=(100,150),xticks=range(1,7),yticks=range(100,151,10),xlabel='Minimum qualifying days',ylabel='Net benefit per 1,000')
b.grid(axis='y',lw=.4,color='#e0e5e8')
for key,co,m in [('fallback',blue,'o'),('all',teal,'^'),('none',ochre,'s')]:
 b.plot(d.days,d[key]*1000,color=co,marker=m,ms=3.8,mew=.45,mec='white',lw=1.1)
for y,txt,co in [(146,'Age and sex as fallback',blue),(135.6,'Refer all if unscored',teal),(103,'No referral if unscored',ochre)]:
 b.text(.99,y,txt,color=co,size=6.8)
c=f.add_axes([.774,.185,.21,.65])
c.set(xlim=(-4,2),ylim=(6.55,.45),yticks=range(1,7),xticks=[-4,-2,0,2],xlabel='Net benefit difference\nper 1,000',ylabel='Minimum qualifying days')
c.axvline(0,color='#545f67',lw=.7,ls=(0,(3,2)))
c.errorbar(d.delta*1000,d.days,xerr=1960*d.se,fmt='o',ms=4,color=blue,ecolor=blue,elinewidth=.9,capsize=2,mew=.7)
f.savefig(p.parent/'figures/coverage.pdf')
f.savefig(p/'Figure1.png',dpi=200)
