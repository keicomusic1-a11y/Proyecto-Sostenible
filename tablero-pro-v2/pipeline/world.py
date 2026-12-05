import json,csv,math,sys
d=json.load(open('/home/user/site/data.json'))
C=d['countries']
cn={}
for r in csv.DictReader(open('/tmp/dl/owid/co2.csv')):
    if len(r['iso_code'])==3: cn[r['country']]=r['iso_code']
cn.update({'Democratic Republic of the Congo':'COD','Turkey':'TUR','Vietnam':'VNM','Cote d\'Ivoire':'CIV','Czechia':'CZE','United States':'USA'})
miss=[]
for l in open('/tmp/work/world/iqc.txt'):
    n,v=l.strip().split(';'); iso=cn.get(n)
    if not iso: miss.append(n); continue
    C.setdefault(iso,{})['pmiq']=float(v)
print('IQ unmatched',miss,file=sys.stderr)
valid=set(cn.values())
for k in ('mort','water','cook','pm25'):
    for l in open(f'/tmp/work/world/{k}.txt'):
        iso,y,v=l.strip().split(';')
        if iso not in valid: continue
        C.setdefault(iso,{})[k]=round(float(v),2); C[iso][k+'_y']=int(y)
IND=[('pm25','A',.20,0),('ghg','A',.10,0),('coal','A',.10,0),('mort','A',.10,0),('ren','B',.125,1),('water','B',.125,0),('epi','B',.125,1),('cook','B',.125,1)]
TH={'pm25':(5,35,0),'ghg':(3,7,0),'coal':(10,40,0),'mort':(25,75,0),'ren':(30,10,1),'water':(25,75,0),'epi':(55,40,1),'cook':(95,70,1)}
tv=lambda k,v: math.log10(1+v) if k=='water' else v
U=[iso for iso,c in C.items() if sum(1 for k,*_ in IND if c.get(k) is not None)>=6 and c.get('pm25') is not None]
rng={}
for k,*_ in IND:
    vals=[tv(k,C[i][k]) for i in U if C[i].get(k) is not None]; rng[k]=(min(vals),max(vals))
for i in U:
    c=C[i]; c['nn']={}; c['st']={}
    for k,ax,w,hb in IND:
        v=c.get(k)
        if v is None: continue
        lo,hi=rng[k]; x=(tv(k,v)-lo)/(hi-lo)*100; c['nn'][k]=round(100-x if hb else x,1)
        g,a,h=TH[k]; c['st'][k]=('v' if v>=g else 'a' if v>=a else 'r') if h else ('v' if v<=g else 'a' if v<=a else 'r')
    c['rojos']=sum(1 for s in c['st'].values() if s=='r'); c['cov']=len(c['nn'])
d['wnorm']={k:list(v) for k,v in rng.items()}
# fill spanish names for countries lacking es
json.dump(d,open('/home/user/site/data.json','w'),separators=(',',':'),ensure_ascii=False)
print('countries in index',len(U))
# preview ranking with default weights
def sc(c):
    s={}
    for ax in 'AB':
        ks=[(k,w) for k,a,w,h in IND if a==ax and k in c['nn']]; W=sum(w for _,w in ks); s[ax]=sum(c['nn'][k]*w for k,w in ks)/W
    return (s['A']+s['B'])/2
R=sorted(U,key=lambda i:-sc(C[i]))
print([(i,round(sc(C[i]),1),C[i]['rojos']) for i in R[:15]]); print([(i,round(sc(C[i]),1)) for i in R[-10:]])
