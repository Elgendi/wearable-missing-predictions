from pathlib import Path
import sys,urllib.request,hashlib
import numpy as np,pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
out=Path(__file__).resolve().parent
root=Path(sys.argv[1]) if len(sys.argv)>1 else out/'data'
root.mkdir(exist_ok=True)
def sample(c):
 def get(name):
    f=root/(name+'_'+c+'.xpt')
    url='https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/'+('2011' if c=='G' else '2013')+'/DataFiles/'+f.name
    if not f.exists():urllib.request.urlretrieve(url,f)
    print(f.name,hashlib.sha256(f.read_bytes()).hexdigest())
    return pd.read_sas(f).set_index('SEQN')
 d=get('DEMO').join(get('DIQ')[['DIQ010']]).join(get('GHB'))
 d=d.query('RIDAGEYR>=20 and RIDSTATR==2')
 print('examined',len(d))
 d=d[d.DIQ010==2]
 print('no diabetes',len(d))
 d=d.dropna(subset=['LBXGH']).copy()
 d['y']=(d.LBXGH.round(1)>=5.7).astype(int)
 a=get('PAXDAY')
 print('eligible, positives, with any rows',len(d),d.y.sum(),d.index.isin(a.index).sum())
 a=a[(a.PAXTMD==1440)&((a.PAXWWMD+a.PAXSWMD)>=1200)&(a.PAXMTSD>=0)]
 assert not a.reset_index().duplicated(['SEQN','PAXDAYD']).any()
 d=d.join(a.groupby(level=0).PAXMTSD.agg(['size','mean'])).fillna({'size':0})
 print(d.groupby('size').y.agg(['size','sum']))
 return d
g,h=map(sample,'GH')
base=['RIDAGEYR','RIAGENDR']
def score(cols,train,test):
 model=make_pipeline(StandardScaler(),LogisticRegression(C=1,max_iter=2000,tol=1e-9))
 return model.fit(train[cols],train.y).predict_proba(test[cols])[:,1]
u=score(base,g,h)
m=score(base+['mean'],g[g['size']>=1],h[h['size']>=1])
h['u']=u
h.loc[h['size']>=1,'m']=m
rows=[]
for k in range(1,7):
 s=h['size']>=k
 z=h[s]
 a=h[~s]
 print(k,len(z),len(a),a.y.sum(),a.y.mean(),z.RIDAGEYR.mean(),a.RIDAGEYR.mean())
 for t in [.1,.2,.3,.4,.5]:
    value=h.y-(1-h.y)*t/(1-t)
    rules={'base':h.u>=t,'none':h.m.ge(t)&s,'all':h.m.ge(t)|~s,'fallback':h.m.where(s,h.u)>=t}
    r=dict(days=k,t=t,scored=len(z),unscored=len(a),unscored_positive=a.y.sum(),auc=roc_auc_score(z.y,z.m),base_auc=roc_auc_score(z.y,z.u),gap=(z.m-z.y).mean(),brier=((z.m-z.y)**2).mean())
    for name,v in rules.items():
        r[name]=(v*value).mean()
        r[name+'_n']=v.sum()
        r[name+'_tp']=h.y[v].sum()
    diff=(rules['fallback'].astype(int)-rules['base'].astype(int))*value
    assert np.isclose(r['all']-r['none'],(a.y.sum()-len(a)*t)/len(h)/(1-t))
    # Delete one primary sampling unit within strata and upweight its peers.
    agg=diff.groupby([h.SDMVSTRA,h.SDMVPSU]).agg(['sum','size'])
    var=0
    for _,b in agg.groupby(level=0):
        n=len(b)
        assert n>1
        jk=(diff.sum()+(b['sum'].sum()-n*b['sum'])/(n-1))/(len(h)+(b['size'].sum()-n*b['size'])/(n-1))
        var+=(n-1)/n*((jk-jk.mean())**2).sum()
    r['delta']=diff.mean()
    r['se']=var**.5
    rows.append(r)
df=pd.DataFrame(rows)
df.to_csv(out/'results.csv',index=False)
print(df[df.t==.2].round(5).to_string(index=False))
