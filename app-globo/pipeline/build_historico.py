# Series históricas reales: OWID (países, 2000-2024) y EDGAR / JRC GHS-UCDB (ciudades).
import pandas as pd,json,numpy as np
S='/mnt/user-data/uploads/Downloads/datos_ciudades_tablero/'
D=json.load(open('/home/user/site/data.json'));W=json.load(open('/home/user/site/ciudades_mundo.json'))
c=pd.read_csv('/tmp/owid/co2.csv',usecols=['iso_code','year','ghg_per_capita']);e=pd.read_csv('/tmp/owid/energy.csv',usecols=['iso_code','year','coal_share_elec','renewables_share_energy'])
m=c.merge(e,on=['iso_code','year'],how='outer');m=m[(m.year>=2000)&(m.year<=2025)]
YP=list(range(2000,2026));P={}
for iso in D['countries']:
    x=m[m.iso_code==iso].set_index('year')
    if x.empty:continue
    ser=lambda col:[None if (y not in x.index or pd.isna(x.at[y,col])) else round(float(x.at[y,col]),2) for y in YP]
    d={'ghg':ser('ghg_per_capita'),'coal':ser('coal_share_elec'),'ren':ser('renewables_share_energy')}
    if any(v is not None for s in d.values() for v in s):P[iso]=d
ids=[r[0] for r in W['r']]
ed=pd.read_csv(S+'edgar_series.csv').set_index('ID_UC_G0')
gr=pd.read_csv(S+'GHS_UCDB_THEME_GREENNESS_GLOBE_R2024A.csv',encoding='latin-1',na_values=['-']);gr.columns=[k.replace('ï»¿','') for k in gr.columns];gr=gr.set_index('ID_UC_G0')
cl=pd.read_csv(S+'GHS_UCDB_THEME_CLIMATE_GLOBE_R2024A.csv',encoding='latin-1',na_values=['-']);cl.columns=[k.replace('ï»¿','') for k in cl.columns];cl=cl.set_index('ID_UC_G0')
YE=[1975,1990,2000,2005,2010,2015,2020,2022];YG=[1985,1990,1995,2000,2005,2010,2015,2020,2025];YH=[1970,1980,1990,2000,2010,2020]
def num(v,d):
    try:
        v=float(v);return None if np.isnan(v) else round(v,d)
    except: return None
C={}
for i in ids:
    g=[int(ed.at[i,f'GHG_{y}']) if i in ed.index else None for y in YE]
    p=[num(ed.at[i,f'PM25_{y}'],1) if i in ed.index else None for y in YE]
    n=[num(gr.at[i,f'GR_AVG_GRN_{y}'],3) if i in gr.index and f'GR_AVG_GRN_{y}' in gr.columns else None for y in YG]
    h=[num(cl.at[i,f'CL_UTC_T32_{y}'],0) if i in cl.index and f'CL_UTC_T32_{y}' in cl.columns else None for y in YH]
    r=lambda v,f:None if v is None else f(v)
    C[i]=[r(x,lambda v:round(v/1000,1) if v<1e5 else round(v/1000)) for x in g]+[r(x,lambda v:round(v)) for x in p]+[r(x,lambda v:round(v*100)) for x in n]+[r(x,int) for x in h]
out={'yp':YP,'p':P,'ye':YE,'yg':YG,'yh':YH,'c':[C[i] for i in ids],'cid':ids,'u':{'ghg':'kt CO2e (ghg/1000)','pm25':'t','ndvi':'x100','heat':'días'},
 'src':{'p':'Our World in Data (Global Carbon Project/Jones et al.; Ember; Energy Institute), descargado el 5-12-2026','e':'JRC EDGAR emisiones en áreas urbanas v2024','g':'JRC GHS-UCDB R2024A, tema Verdor (NDVI de Landsat)','h':'JRC GHS-UCDB R2024A, tema Clima (UTCI de ERA5)'}}
json.dump(out,open('/home/user/site/historico.json','w'),separators=(',',':'))
print(len(P),len(C),[k for k in gr.columns if k.startswith('GR_AVG')],[k for k in cl.columns if k.startswith('CL_UTC')])
print(C[ids[0]])
