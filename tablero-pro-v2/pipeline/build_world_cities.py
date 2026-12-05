# Construye ciudades_mundo.json: 11.422 centros urbanos (GHS-UCDB R2024A, JRC) con indicadores reales.
import pandas as pd,json,numpy as np
SRC='/mnt/user-data/uploads/Downloads/datos_ciudades_tablero/'
df=pd.read_pickle('/tmp/ucdb.pkl')
m=json.load(open('/tmp/gad2iso.json'));m.update({'Cuba':'CUB','Netherlands':'NLD','United Kingdom':'GBR'})
D=json.load(open('/home/user/site/data.json'));C=D['countries']
df['iso']=df.GC_CNT_GAD_2025.map(m)
for k in ['pm25','coal','ren','epi']: df['c_'+k]=df.iso.map(lambda i:(C.get(i) or {}).get(k))
df['ct']=df.iso.map(lambda i:(C.get(i) or {}).get('ct'))
df['ndvi']=pd.to_numeric(df.GR_AVG_GRN_2025,errors='coerce')
df['heat']=pd.to_numeric(df.CL_UTC_T32_2020,errors='coerce')
# (columna, mayor=peor?)
IND=[('c_pm25',1),('ghgpc',1),('pmepc',1),('c_coal',1),('ndvi',0),('c_ren',0),('c_epi',0),('heat',1)]
for c,worse in IND:
    v=pd.to_numeric(df[c],errors='coerce')
    p=v.rank(pct=True,method='average')*100
    df['n_'+c]=p if worse else v.rank(pct=True,method='average',ascending=False)*100  # percentil: 0 mejor, 100 peor
    df.loc[v.isna(),'n_'+c]=np.nan
A=[f'n_{c}' for c,_ in IND[:4]];B=[f'n_{c}' for c,_ in IND[4:]]
df['cov']=df[A+B].notna().sum(axis=1)
df['sa']=df[A].mean(axis=1);df['sb']=df[B].mean(axis=1);df['iug']=(df.sa+df.sb)/2
ok=df[df['cov']>=6].copy()
ok=ok.sort_values('iug',ascending=False);ok['rk']=range(1,len(ok)+1)
q=pd.qcut(ok.iug,5,labels=[1,2,3,4,5]).astype(int);ok['q']=q
sec=['Energy','Industry','Residential','Transport','Agriculture','Waste']
def shares(r):
    t=sum(r[f'GHG_{s}_2022'] for s in sec);return [round(100*r[f'GHG_{s}_2022']/t) if t>0 else 0 for s in sec]
r1=lambda x,d=2:None if pd.isna(x) else round(float(x),d)
rows=[[int(r.ID_UC_G0),r.GC_UCN_MAI_2025,r.iso,r1(r.lat,3),r1(r.lon,3),int(round(r.GC_POP_TOT_2025)),r1(r.ghgpc,3),r1(r.pmepc,3),r1(r.ndvi,3),r1(r.heat,0),r1(r.iug,1),r1(r.sa,1),r1(r.sb,1),int(r.rk),int(r.q),shares(r),int(r.GC_UCM_CAP==1),int(r['cov']),r.GC_PLS_SCR_2025[0]] for r in ok.itertuples()] if False else None
recs=[]
for _,r in ok.iterrows():
    recs.append([int(r.ID_UC_G0),r.GC_UCN_MAI_2025,r.iso,r1(r.lat,3),r1(r.lon,3),int(round(r.GC_POP_TOT_2025)),r1(r.ghgpc,3),r1(r.pmepc,3),r1(r.ndvi,3),r1(r.heat,0),r1(r.iug,1),r1(r.sa,1),r1(r.sb,1),int(r.rk),int(r.q),shares(r),int(r.GC_UCM_CAP==1),int(r['cov']),r.GC_PLS_SCR_2025[0]])
out={'f':['id','n','iso','lat','lon','pop','ghgpc','pmepc','ndvi','heat','iug','sa','sb','rk','q','sec','cap','cov','pls'],
     'excl':int((df['cov']<6).sum()),'total':len(df),'r':recs,
     'qcut':[r1(x,1) for x in pd.qcut(ok.iug,5,retbins=True)[1]]}
json.dump(out,open('/home/user/site/ciudades_mundo.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(recs),'excluidas',out['excl'],out['qcut'])
pd.set_option('display.width',220)
print(ok[['GC_UCN_MAI_2025','GC_CNT_GAD_2025','GC_POP_TOT_2025','iug','sa','sb','ghgpc','pmepc','ndvi','heat','c_pm25']].head(15).round(2))
print(ok[ok.GC_POP_TOT_2025>1e6][['GC_UCN_MAI_2025','GC_CNT_GAD_2025','iug']].head(15))
print(ok[ok.GC_POP_TOT_2025>1e6][['GC_UCN_MAI_2025','GC_CNT_GAD_2025','iug']].tail(8))
print(df[df['cov']<6].GC_CNT_GAD_2025.value_counts().head(10))
