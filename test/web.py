import sys,time;sys.path.insert(0,'/home/claude/manakir/test')
from srv import *
from playwright.sync_api import sync_playwright
U=f'http://127.0.0.1:{serve()}/manakir/';out='/home/claude/manakir/test/'
UA='Mozilla/5.0 (Linux; Android 14; SM-A546E) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Mobile Safari/537.36'
with sync_playwright() as p:
    b=p.chromium.launch(args=ARGS);c=b.new_context(viewport={'width':390,'height':760},device_scale_factor=2,has_touch=True,is_mobile=True,user_agent=UA,accept_downloads=True);g=c.new_page()
    g.on('pageerror',lambda e:print('ERR',str(e)[:500]));g.on('console',lambda m:print('C',m.type,m.text[:400]) if m.type in('error','warning') and not any(k in m.text for k in('GL Driver','gl_context','willReadFrequently')) else None);g.on('requestfailed',lambda r:print('FAILED',r.url[-60:],r.failure))
    out_=[];g.on('request',lambda r:out_.append(r.url) if not r.url.startswith((U,'blob:','data:')) else None)
    def W(x,ms):
        t=time.time()
        while not g.evaluate(x):
            if time.time()-t>ms/1000:raise SystemExit('TIMEOUT '+x)
            g.wait_for_timeout(120)
    t=time.time();g.goto(U);W("document.querySelectorAll('.d').length>3",60000);print('open',round(time.time()-t,1),'s');g.wait_for_timeout(5000);print('graphics',g.evaluate('GLN.ok'),'title',g.title());g.screenshot(path=out+'w0.png')
    print('sw',g.evaluate("navigator.serviceWorker.ready.then(r=>[r.scope,!!navigator.serviceWorker.controller])"))
    t=time.time();g.set_input_files('#cam','/home/claude/t/'+(sys.argv[1] if len(sys.argv)>1 else 'ref12.jpg'));g.wait_for_timeout(400);g.screenshot(path=out+'w1.png');W("document.getElementById('load').hidden",120000);print('found',g.evaluate('__t.st().nails.length'),'in',round(time.time()-t,1),'s');g.wait_for_timeout(6000);g.screenshot(path=out+'w2.png')
    g.fill('#wish','red flowers on white');g.click('#wishgo');g.wait_for_timeout(5000);g.screenshot(path=out+'w3.png');print('msg',g.inner_text('#msg'))
    g.fill('#wish','qwerty');g.click('#wishgo');g.wait_for_timeout(300);print('msg',g.inner_text('#msg'))
    g.click('.d:nth-child(1) .fav');print('fav',g.evaluate('JSON.parse(localStorage.nailFavs).length'))
    g.click('#save');g.wait_for_selector('#out[open]',timeout=20000);g.wait_for_timeout(700);g.screenshot(path=out+'w4.png');print('share hidden',g.evaluate("document.getElementById('share').hidden"),'dl hidden',g.evaluate("document.getElementById('dl').hidden"))
    with g.expect_download() as d:g.click('#dl')
    d.value.save_as(out+'saved.jpg');print('saved as',d.value.suggested_filename);g.click('#outx');g.click('#logo');g.wait_for_timeout(500);g.screenshot(path=out+'w5.png');g.click('#aboutx')
    print('went outside the site:',out_)
    # lost graphics
    g.evaluate('GLN.lose()');g.wait_for_timeout(200);print('after loss',g.evaluate('GLN.ok'));g.wait_for_timeout(2500);print('back',g.evaluate('GLN.ok'));g.wait_for_timeout(2500);g.screenshot(path=out+'w6.png')
    # offline
    c.set_offline(True);g.reload();W("document.querySelectorAll('.d').length>3",60000);g.wait_for_timeout(3000);print('offline page',g.title(),'graphics',g.evaluate('GLN.ok'));g.set_input_files('#cam','/home/claude/t/ref12.jpg');g.wait_for_timeout(800);W("document.getElementById('load').hidden||!document.getElementById('again').hidden",120000);print('offline photo: nails',g.evaluate('__t.st().nails.length'),'retry shown',not g.evaluate("document.getElementById('again').hidden"));g.click('#t-fav');g.wait_for_timeout(1500);print('favs kept',g.evaluate("document.querySelectorAll('#favs .d').length"));g.screenshot(path=out+'w7.png')
    print('stores',g.evaluate("caches.keys()"),'sideways',g.evaluate('document.documentElement.scrollWidth'))
