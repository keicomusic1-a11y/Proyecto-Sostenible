import json,csv,unicodedata,re,sys
def norm(s): s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower(); return re.sub(r'[^a-z]','',s)
ISO={'India':'IND','China':'CHN','Pakistan':'PAK','Bangladesh':'BGD','Kazakhstan':'KAZ','Uzbekistan':'UZB','Turkey':'TUR','Tajikistan':'TJK','Vietnam':'VNM','Chad':'TCD','Democratic Republic of the Congo':'COD','Indonesia':'IDN','Rwanda':'RWA','Kuwait':'KWT','Iraq':'IRQ','Uganda':'UGA','South Africa':'ZAF','United Arab Emirates':'ARE','Nepal':'NPL','Philippines':'PHL','Egypt':'EGY','Chile':'CHL','Serbia':'SRB','Gambia':'GMB','Bahrain':'BHR','Nigeria':'NGA'}
ALIAS={'xian':"xian",'haora':'howrah','gurugram':'gurgaon','prayagraj':'allahabad','kuwaitcity':'kuwait','pimprichinchwad':'pimprichinchwad','navimumbai':'navimumbai','vatva':'ahmedabad','howrah':'haora'}
g=json.load(open(sys.argv[1]))['features']
idx={}
for f in g:
    p=f['properties']
    for k in ('name','nameascii','namealt','namepar','meganame','ls_name'):
        if p.get(k):
            for n in str(p[k]).split('|'): idx.setdefault((norm(n),p['adm0_a3']),[]).append(p)
rows=list(csv.DictReader(open(sys.argv[2]),delimiter=';'))
out=[];miss=[]
for r in rows:
    iso=ISO[r['country']]; n=norm(r['city']); n=ALIAS.get(n,n)
    cands=idx.get((n,iso)) or idx.get((n,{'CHN':'CHN'}.get(iso,iso)))
    if not cands: miss.append(r['city']); continue
    p=max(cands,key=lambda p:p['pop_max'])
    out.append(dict(r,iso3=iso,ne_name=p['name'],lat=p['latitude'],lon=p['longitude'],pop=p['pop_max']))
json.dump(out,open(sys.argv[3],'w'),ensure_ascii=False)
big=[o for o in out if o['pop']>=1_000_000]
print(len(out),'matched;',len(miss),'missing;',len(big),'>=1M')
for o in big: print(o['rank'],o['city'],o['country'],o['ne_name'],o['pop'],o['pm25_2025'])
print('MISSING',miss)
