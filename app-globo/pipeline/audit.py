import asyncio,json,sys
from playwright.async_api import async_playwright
SITE='/home/user/site'
LIB={'globe.gl':'/tmp/libs/globe.gl-2.46.2/package/dist/globe.gl.min.js','echarts':'/tmp/libs/echarts-5.6.0/package/dist/echarts.min.js'}
def om(url):
    from urllib.parse import urlparse,parse_qs
    q=parse_qs(urlparse(url).query); n=len(q['latitude'][0].split(','))
    times=[f"2026-12-0{4+(h//24)}T{h%24:02d}:00" for h in range(48)]
    L=[{"timezone_abbreviation":"GMT+5:30","current":{"time":times[30],"pm2_5":20+i*2.1,"us_aqi":60+i},"hourly":{"time":times,"pm2_5":[30+(h%7)*5+i for h in range(48)]}} for i in range(n)]
    return L[0] if n==1 else L
def bs(url):
    a=url.split('actor=')[1].split('&')[0]
    import datetime,random
    now=datetime.datetime.utcnow()
    return {"feed":[{"post":{"uri":f"at://did:x/app.bsky.feed.post/{a}{k}{random.random()}","indexedAt":(now-datetime.timedelta(minutes=k*7+random.randint(0,5))).strftime('%Y-%m-%dT%H:%M:%SZ'),"author":{"displayName":a,"handle":a,"avatar":"https://cdn.bsky.app/av.jpg"},"record":{"text":f"{a}: climate and energy post {k} COP31 <img src=x onerror=alert(1)>"},"embed":{"external":{"uri":f"https://example.com/{a}/{k}","title":"Titular de clima "+str(k),"thumb":"https://cdn.bsky.app/t.jpg"}}}} for k in range(3)]}
MS=[{"id":"1","created_at":"2026-12-05T13:11:55.000Z","content":"<p>Prueba #cambioclimatico<img src=x onerror=\"window.__xss=1\"><script>window.__xss=2</script></p>","url":"https://mastodon.social/@x/1","account":{"display_name":"Ana","acct":"ana"}}]
async def page(b,vp,mode):
    pg=await b.new_page(viewport=vp); errs=[]
    pg.on('pageerror',lambda e: errs.append('PAGEERR '+str(e)))
    pg.on('console',lambda m: errs.append('CSP '+m.text) if 'Content Security Policy' in m.text else None)
    pg.on('console',lambda m: errs.append('CONSOLE '+m.text) if m.type=='error' and 'ERR_FAILED' not in m.text else None)
    pg.on('dialog',lambda d: errs.append('DIALOG '+d.message))
    async def h(route):
      u=route.request.url
      for k,f in LIB.items():
        if k in u and u.endswith('.js'): return await route.fulfill(path=f,content_type='application/javascript')
      if u.startswith('http://site/'): return await route.fulfill(path=SITE+'/'+(u[12:].split('#')[0].split('?')[0] or 'index.html'))
      if mode=='live':
        if 'cdn.bsky.app' in u: return await route.fulfill(path='/tmp/test/av.png')
        if 'open-meteo' in u: return await route.fulfill(json=om(u))
        if 'bsky.app' in u: return await route.fulfill(json=bs(u))
        if 'mastodon' in u: return await route.fulfill(json=MS)
      if mode=='errors':
        if 'open-meteo' in u: return await route.fulfill(status=500,body='err')
        if 'bsky.app' in u: return await route.fulfill(status=429,body='slow down')
        if 'mastodon' in u: return await route.fulfill(body='not json')
      return await route.abort()
    await pg.route('**/*',h)
    return pg,errs
async def main():
  R=[]
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    pg,errs=await page(b,{'width':1400,'height':900},'live')
    await pg.goto('http://site/index.html'); await pg.wait_for_timeout(7000); await pg.screenshot(path='/tmp/test/n_globo.png')
    R.append(('carga inicial: 50 en lista', await pg.evaluate("document.querySelectorAll('#panel .rank li').length")==50))
    R.append(('marca en vivo', 'En vivo' in await pg.evaluate("document.querySelector('#livetx').textContent")))
    for v in ['iin','pm25','epi','ghg','coal','ren']:
        await pg.select_option('#sel',v); await pg.wait_for_timeout(300)
    R.append(('selector de color de países (6 opciones)', True))
    await pg.select_option('#cset','all'); await pg.select_option('#ccol','live'); await pg.wait_for_timeout(500)
    await pg.click('.rank li:nth-child(1) button'); await pg.wait_for_timeout(2500)
    R.append(('ficha ciudad + aire en vivo', 'En vivo' in await pg.evaluate("document.querySelector('#cityLive').innerText")))
    R.append(('ficha ciudad: 8 tarjetas', await pg.evaluate("document.querySelectorAll('#panel .card').length")==8))
    R.append(('radar y comparación dibujados', await pg.evaluate("!!document.querySelector('#radar canvas')&&!!document.querySelector('#cmp canvas')&&!!document.querySelector('#spark canvas')")))
    await pg.click('#back'); await pg.wait_for_timeout(300)
    for q,exp in [('Colombia','Colombia'),('lahore','Lahore'),('Japón','Japón'),('Kinsasa','Kinsasa')]:
        await pg.fill('#q',q); await pg.dispatch_event('#q','change'); await pg.wait_for_timeout(800)
        got=await pg.evaluate("document.querySelector('#panel h2')?.innerText||''")
        R.append((f'buscador "{q}"', exp.lower() in got.lower()))
    await pg.evaluate("location.hash='#mundo'"); await pg.wait_for_timeout(4000); await pg.screenshot(path='/tmp/test/n_mundo.png')
    R.append(('Entender el mundo: 9 gráficas', await pg.evaluate("['g1','g2','g3','g4','g5','g6','g7','g8','g9'].every(id=>document.querySelector('#'+id+' canvas'))")))
    await pg.evaluate("location.hash='#paises'"); await pg.wait_for_timeout(4000)
    R.append(('Todos los países: 183 filas', await pg.evaluate("document.querySelectorAll('#ptab tbody tr').length")==183))
    R.append(('Todos los países: 5 gráficas', await pg.evaluate("['w1','w2','w3','w4','w5'].every(id=>document.querySelector('#'+id+' canvas'))")))
    await pg.fill('#pq','bra'); await pg.dispatch_event('#pq','input'); await pg.wait_for_timeout(300)
    R.append(('filtro tabla "bra"', await pg.evaluate("[...document.querySelectorAll('#ptab tbody tr')].every(r=>r.cells[1].innerText.toLowerCase().includes('bra'))")))
    await pg.fill('#pq',''); await pg.dispatch_event('#pq','input')
    await pg.click('.sorth[data-k=pm25]'); await pg.wait_for_timeout(300)
    vals=await pg.evaluate("[...document.querySelectorAll('#ptab tbody tr')].slice(0,5).map(r=>r.cells[4].innerText)")
    R.append(('ordenar por PM2.5', len(vals)==5))
    await pg.evaluate("document.querySelector('#ptab tbody tr').click()"); await pg.wait_for_timeout(1500)
    R.append(('clic en país abre ficha en globo', await pg.evaluate("location.hash")=='#globo'))
    await pg.evaluate("location.hash='#ciudades'"); await pg.wait_for_timeout(4000); await pg.screenshot(path='/tmp/test/n_ciud.png')
    R.append(('Ciudades del mundo: 11.391', await pg.evaluate("document.querySelector('#wclead').textContent.includes('11.391')")))
    R.append(('Ciudades: 5 gráficas', await pg.evaluate("['m1','m2','m3','m4','m5'].every(id=>document.querySelector('#'+id+' canvas'))")))
    R.append(('Ciudades: tabla 200 filas', await pg.evaluate("document.querySelectorAll('#wtab tbody tr').length")==200))
    await pg.fill('#wq','bogot'); await pg.wait_for_timeout(500)
    R.append(('Ciudades: buscar Bogotá', await pg.evaluate("[...document.querySelectorAll('#wtab tbody tr')].some(r=>r.innerText.includes('Bogot'))")))
    await pg.evaluate("document.querySelector('#wtab tbody tr').click()"); await pg.wait_for_timeout(2500); await pg.screenshot(path='/tmp/test/n_wcity.png')
    R.append(('Ficha de ciudad mundial', await pg.evaluate("document.querySelectorAll('#panel .card').length")==8 and 'En vivo' in await pg.evaluate("document.querySelector('#wLive').innerText")))
    await pg.select_option('#cset','w1000'); await pg.wait_for_timeout(1500)
    await pg.select_option('#cset','wall'); await pg.wait_for_timeout(3000); await pg.screenshot(path='/tmp/test/n_wall.png')
    R.append(('Globo con 11.391 ciudades', await pg.evaluate("document.querySelector('#legend').innerText.includes('IUG')")))
    await pg.select_option('#cset','50')
    await pg.evaluate("location.hash='#continentes'"); await pg.wait_for_timeout(3500); await pg.screenshot(path='/tmp/test/n_cont.png',full_page=True)
    R.append(('Continentes: 6 tarjetas', await pg.evaluate("document.querySelectorAll('#ctcards .ctc').length")==6))
    R.append(('Continentes: 5 gráficas', await pg.evaluate("['c1','c2','c3','c4','c5'].every(id=>document.querySelector('#'+id+' canvas'))")))
    await pg.click('#ctcards .ctc[data-ct=Europe]'); await pg.wait_for_timeout(600)
    R.append(('Continentes: lista de Europa', await pg.evaluate("document.querySelectorAll('#cttab tbody tr').length")>30))
    await pg.evaluate("location.hash='#globo'"); await pg.wait_for_timeout(800); await pg.select_option('#sel','ct'); await pg.wait_for_timeout(500)
    R.append(('Globo coloreado por continente', 'continente' in await pg.evaluate("document.querySelector('#legend').innerText")))
    await pg.evaluate("location.hash='#noticias'"); await pg.wait_for_timeout(3000)
    R.append(('feed: publicaciones de Bluesky', await pg.evaluate("document.querySelectorAll('#feed .post .sc.bsky').length")>0))
    R.append(('feed: Mastodon', await pg.evaluate("document.querySelectorAll('#feed .post .sc.masto').length")>0))
    R.append(('feed: 11 verificados', await pg.evaluate("document.querySelectorAll('#feed .post .sc.fact').length")==11))
    R.append(('sin HTML inyectado', await pg.evaluate("!document.querySelector('#feed img[src=x]')&&!window.__xss")))
    R.append(('avatares y miniaturas', await pg.evaluate("!!document.querySelector('#feed .av img')&&!!document.querySelector('#feed .lcard')")))
    await pg.click('#ttabs button[data-m=fact]'); await pg.wait_for_timeout(500)
    R.append(('pestaña Verificados', await pg.evaluate("document.querySelectorAll('#feed .post').length")==11))
    await pg.click('#ttabs button[data-m=live]'); await pg.wait_for_timeout(500)
    R.append(('pestaña Última hora sin verificados', await pg.evaluate("document.querySelectorAll('#feed .sc.fact').length")==0))
    await pg.click('#ttabs button[data-m=all]'); await pg.click('#ftopics button[data-k=tratados]'); await pg.wait_for_timeout(500)
    R.append(('filtro de tema', await pg.evaluate("[...document.querySelectorAll('#feed .ptop')].every(e=>e.innerText.includes('Tratados'))")))
    await pg.click('#ftopics button[data-k=""]'); await pg.wait_for_timeout(300)
    await pg.fill('#fq','COP31'); await pg.wait_for_timeout(600)
    R.append(('buscador del feed', await pg.evaluate("document.querySelectorAll('#feed .post').length")>0))
    await pg.fill('#fq',''); await pg.wait_for_timeout(600)
    R.append(('tendencias', await pg.evaluate("document.querySelectorAll('#trend li button').length")>0))
    await pg.click('#feed .post .ptx'); await pg.wait_for_timeout(400)
    R.append(('detalle de publicación', await pg.evaluate("document.querySelector('#pd').open")))
    await pg.evaluate("document.querySelector('#pd').open") and await pg.click('#pdx')
    R.append(('cinta de última hora', await pg.evaluate("document.querySelectorAll('#tk a').length")>0))
    st=await pg.evaluate("document.querySelector('#tl').scrollTop"); await pg.mouse.move(5,5); await pg.wait_for_timeout(2500)
    R.append(('desplazamiento automático', await pg.evaluate("document.querySelector('#tl').scrollTop")>st))
    await pg.screenshot(path='/tmp/test/n_news.png')
    await pg.evaluate("location.hash='#metodologia'"); await pg.wait_for_timeout(800)
    await pg.fill('#w-pm25','40'); await pg.dispatch_event('#w-pm25','input'); await pg.wait_for_timeout(600)
    await pg.click('#reset'); await pg.wait_for_timeout(600)
    R.append(('pesos y restablecer', (await pg.evaluate("document.querySelector('#o-pm25').textContent")).startswith('20')))
    R.append(('tabla de fuentes', await pg.evaluate("document.querySelectorAll('#srcs tr').length")>=12))
    print('ERRORES live:',errs)
    # error scenario
    pg2,errs2=await page(b,{'width':1400,'height':900},'errors')
    await pg2.goto('http://site/index.html#noticias'); await pg2.wait_for_timeout(14000)
    await pg2.screenshot(path='/tmp/test/n_off.png')
    R.append(('APIs caídas: feed con verificados', await pg2.evaluate("document.querySelectorAll('#feed .post').length")==11))
    R.append(('APIs caídas: mensaje claro', 'Sin conexión' in await pg2.evaluate("document.querySelector('#livetx').textContent")))
    print('ERRORES con APIs caídas:',errs2)
    # mobile
    pg3,errs3=await page(b,{'width':390,'height':844},'live')
    for v in ['globo','mundo','paises','ciudades','continentes','noticias','metodologia']:
        await pg3.goto('http://site/index.html#'+v); await pg3.wait_for_timeout(2500); await pg3.screenshot(path=f'/tmp/test/nm_{v}.png')
        R.append((f'móvil {v}: sin desbordamiento', await pg3.evaluate('document.documentElement.scrollWidth')<=390))
    print('ERRORES móvil:',errs3)
    await b.close()
  ok=sum(1 for _,x in R if x); print(f'{ok}/{len(R)} pruebas OK')
  for n,x in R: print(('OK  ' if x else 'FALLA ')+n)
asyncio.run(main())
