import json
s=open('/home/user/site/index.html').read()
for url,p in [('https://cdn.jsdelivr.net/npm/globe.gl@2.46.2/dist/globe.gl.min.js','/tmp/libs/globe.gl-2.46.2/package/dist/globe.gl.min.js'),('https://cdn.jsdelivr.net/npm/echarts@5.6.0/dist/echarts.min.js','/tmp/libs/echarts-5.6.0/package/dist/echarts.min.js'),('https://cdn.jsdelivr.net/npm/html2canvas@1.4.1/dist/html2canvas.min.js','/tmp/libs/h2c/package/dist/html2canvas.min.js')]:
    tag=f'<script src="{url}"></script>';assert tag in s
    s=s.replace(tag,'<script>'+open(p).read().replace('</script','<\\/script')+'</script>')
d=open('/home/user/site/data.json').read();g=open('/home/user/site/countries.geojson').read()
old="Promise.all([fetch('data.json').then(r=>r.json()),fetch('countries.geojson').then(r=>r.json())])"
assert old in s
s=s.replace(old,"Promise.resolve([window.__DATA,window.__GEO])")
w=open('/home/user/site/ciudades_mundo.json').read()
s=s.replace('<script>\n{','<script>window.__DATA='+d.strip()+';window.__GEO='+g.strip()+';window.__WC='+w.strip()+';window.__HIST='+open('/home/user/site/historico.json').read().strip()+';</script>\n<script>\n{',1)
open('/home/user/globo_insostenibilidad_urbana.html','w').write(s)
print(len(s))
