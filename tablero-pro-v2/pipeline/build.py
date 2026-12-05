import json,csv,sys
m=json.load(open('/tmp/work/matched.json'))
# universe: >=1M, drop ambiguous names, dedupe by NE place keeping best-ranked
DROP={('65','Aurangabad'),('230','Suzhou')}
seen={};U=[]
for r in sorted(m,key=lambda r:int(r['rank'])):
    if r['pop']<1_000_000 or (r['rank'],r['city']) in DROP: continue
    k=(r['ne_name'],r['iso3'])
    if k in seen: continue
    seen[k]=1;U.append(r)
print('universe',len(U))
def latest(path,col):
    d={}
    for row in csv.DictReader(open(path)):
        iso=row['iso_code']
        if len(iso)!=3 or not row.get(col): continue
        y=int(row['year'])
        if iso not in d or y>d[iso][0]: d[iso]=(y,float(row[col]))
    return d
co2='/tmp/dl/owid/co2.csv'; en='/tmp/dl/owid/energy.csv'
ghg=latest(co2,'ghg_per_capita'); coal=latest(en,'coal_share_elec'); ren=latest(en,'renewables_share_energy'); pop=latest(co2,'population')
cnames={}
for row in csv.DictReader(open(co2)): cnames[row['iso_code']]=row['country']
def wb(txt):
    d={}
    for l in txt.strip().splitlines():
        iso,_,y,v=l.split(';'); d[iso]=(int(y),float(v))
    return d
water=wb(open('/tmp/work/wb_water.txt').read()); mort=wb(open('/tmp/work/wb_mort.txt').read()); cook=wb(open('/tmp/work/wb_cook.txt').read())
EPIN={'United States of America':'USA','Czech Republic':'CZE','Turkiye':'TUR','Viet Nam':'VNM','Dem. Rep. Congo':'COD','Republic of Congo':'COG','Brunei Darussalam':'BRN','Cote d\'Ivoire':'CIV','Russia':'RUS','South Korea':'KOR','Laos':'LAO','Iran':'IRN','Micronesia':'FSM','Cabo Verde':'CPV','Sao Tome and Principe':'STP','Bahamas':'BHS','Gambia':'GMB','Eswatini':'SWZ','Moldova':'MDA','Syria':'SYR','Taiwan':'TWN','Timor-Leste':'TLS','Bolivia':'BOL','Venezuela':'VEN','Tanzania':'TZA','North Macedonia':'MKD','Saint Vincent and the Grenadines':'VCT','Saint Lucia':'LCA','Kyrgyzstan':'KGZ','Slovakia':'SVK'}
name2iso={v:k for k,v in cnames.items() if len(k)==3}
epi={}
for l in open('/tmp/work/epi.txt'):
    rk,c,s=l.strip().split(';'); iso=EPIN.get(c) or name2iso.get(c)
    if iso: epi[iso]=(2024,float(s),int(rk))
    else: print('EPI unmatched',c,file=sys.stderr)
IND=[('pm25','A',0.20,False),('ghg','A',0.10,False),('coal','A',0.10,False),('mort','A',0.10,False),
     ('ren','B',0.125,True),('water','B',0.125,False),('epi','B',0.125,True),('cook','B',0.125,True)]
src={'ghg':ghg,'coal':coal,'mort':mort,'ren':ren,'water':water,'epi':epi,'cook':cook}
for r in U:
    iso=r['iso3']; r['ind']={'pm25':[2025,float(r['pm25_2025'])]}
    for k,d in src.items():
        if iso in d: r['ind'][k]=[d[iso][0],round(d[iso][1],2)]
# water stress: log-scale due to extreme values (Kuwait 3850%)
import math
def tv(k,v): return math.log10(1+v) if k=='water' else v
def pct(a,p):
    a=sorted(a); i=(len(a)-1)*p; lo=int(i); hi=min(lo+1,len(a)-1); return a[lo]+(a[hi]-a[lo])*(i-lo)
norm={}
for k,ax,w,hib in IND:
    vals=[tv(k,r['ind'][k][1]) for r in U if k in r['ind']]
    lo,hi=min(vals),max(vals); norm[k]=(lo,hi)
for r in U:
    r['n']={}
    for k,ax,w,hib in IND:
        if k not in r['ind']: continue
        lo,hi=norm[k]; x=(min(max(tv(k,r['ind'][k][1]),lo),hi)-lo)/(hi-lo or 1)*100
        r['n'][k]=round(100-x if hib else x,1)
    def sub(ax):
        ks=[(k,w) for k,a,w,h in IND if a==ax and k in r['n']]; W=sum(w for _,w in ks)
        return sum(r['n'][k]*w for k,w in ks)/W
    r['sa'],r['sb']=round(sub('A'),1),round(sub('B'),1)
    r['iiu']=round((r['sa']+r['sb'])/2,1)
    r['cov']=len(r['n'])
    TH={'pm25':(5,35,0),'ghg':(3,7,0),'coal':(10,40,0),'mort':(25,75,0),'ren':(30,10,1),'water':(25,75,0),'epi':(55,40,1),'cook':(95,70,1)}
    r['st']={}
    for k,(g,a,hb) in TH.items():
        if k not in r['ind']: continue
        v=r['ind'][k][1]
        r['st'][k]=('v' if v>=g else 'a' if v>=a else 'r') if hb else ('v' if v<=g else 'a' if v<=a else 'r')
    rojos=sum(1 for x in r['st'].values() if x=='r')
    r['cls']='ns' if (rojos>=4 or r['iiu']>=50) else ('s' if rojos<=1 and r['iiu']<30 else 't')
    r['rojos']=rojos
U=[r for r in U if r['cov']>=6]
U.sort(key=lambda r:-r['iiu'])
for i,r in enumerate(U): r['pos']=i+1
for r in U[:52]: print(r['pos'],r['city'],r['iso3'],r['iiu'],r['sa'],r['sb'],r['cov'],r['cls'],r['rojos'])
# countries for globe coloring + world charts
C={}
for iso in set(list(ghg)+list(epi)):
    C[iso]={'n':cnames.get(iso,iso)}
    for k,d in (('ghg',ghg),('coal',coal),('ren',ren),('epi',epi),('pop',pop)):
        if iso in d: C[iso][k]=round(d[iso][1],2); C[iso][k+'_y']=d[iso][0]
    if iso in epi: C[iso]['epi_rk']=epi[iso][2]
for iso,d in (('water',water),('mort',mort),('cook',cook)):
    pass
for k,d in (('water',water),('mort',mort),('cook',cook)):
    for iso,(y,v) in d.items(): C.setdefault(iso,{})[k]=v; C[iso][k+'_y']=y
out={'cities':[{k:r[k] for k in ('pos','rank','city','country','iso3','lat','lon','pop','ind','n','sa','sb','iiu','cov','st','cls','rojos')} for r in U],'norm':norm,'countries':C}
json.dump(out,open('/tmp/work/data.json','w'),ensure_ascii=False,separators=(',',':'))
print('universe after coverage',len(U))
