from audit import *
def bmx(c):
 f=root/('BMX_'+c+'.xpt')
 if not f.exists():urllib.request.urlretrieve('https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/'+('2011' if c=='G' else '2013')+'/DataFiles/'+f.name,f)
 print(f.name,hashlib.sha256(f.read_bytes()).hexdigest())
 return pd.read_sas(f).set_index('SEQN')[['BMXBMI','BMXWAIST']]
G=g.join(bmx('G'))
H=h.join(bmx('H'))
checks=[]
for name in ['original','matched','weighted','anthropometry']:
 cols=base+(['BMXBMI','BMXWAIST'] if name=='anthropometry' else [])
 train=G.dropna(subset=cols)
 test=H.dropna(subset=cols).copy()
 shared=train[train['size']>=1]
 if name in ['matched','anthropometry']:train=shared
 test['u']=score(cols,train,test)
 valid=test['size']>=1
 test.loc[valid,'m']=score(cols+['mean'],shared,test[valid])
 w=test.WTMEC2YR if name=='weighted' else pd.Series(1.,index=test.index)
 assert w.min()>0
 gain=test.y-(1-test.y)*.25
 v=test.m.where(test['size']>=4,test.u)
 diff=(v.ge(.2).astype(int)-test.u.ge(.2).astype(int))*gain*1000
 theta=np.average(diff,weights=w)
 var=0
 for _,group in test.groupby('SDMVSTRA'):
    psus=group.SDMVPSU.unique()
    n=len(psus)
    assert n>1
    rep=[]
    for unit in psus:
        wr=w.copy()
        wr.loc[group.index]*=n/(n-1)
        wr.loc[group[group.SDMVPSU==unit].index]=0
        rep.append(np.average(diff,weights=wr))
    var+=(n-1)*np.var(rep)
 half=1.96*np.sqrt(var)
 checks.append([name,len(train),len(shared),len(test),theta,theta-half,theta+half])
res=pd.DataFrame(checks,columns=['comparison','benchmark_train','wearable_train','test','difference','lower','upper'])
print(res.to_string(index=False))
res.to_csv(out/'checks.csv',index=False)
