"""The old address after the move: does it lead to the new one, with the saved designs, and clear only its own store?"""
import sys,os,shutil,json,threading,http.server;from urllib.parse import quote
sys.path.insert(0,'/home/claude/manakir/test')
from srv import ARGS
from playwright.sync_api import sync_playwright
M='/home/claude/manakir/';A='/tmp/oldhome/';shutil.rmtree(A,ignore_errors=True);shutil.copytree('/home/claude/jadwalakapp.github.io',A,ignore=shutil.ignore_patterns('.git','manakir'));shutil.copytree(M+'web',A+'manakir')
def serve(d):
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(s,*a):pass
        def end_headers(s):s.send_header('Cache-Control','no-cache');super().end_headers()
        def __init__(s,*a,**k):super().__init__(*a,directory=d,**k)
    s=http.server.ThreadingHTTPServer(('127.0.0.1',0),Q);threading.Thread(target=s.serve_forever,daemon=True).start();return s.server_port
old=f'http://127.0.0.1:{serve(A)}/manakir/';new=f'http://localhost:{serve(M+"web")}/'
with sync_playwright() as p:
    b=p.chromium.launch(args=ARGS);c=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True);g=c.new_page();g.on('pageerror',lambda e:print('ERR',str(e)[:400]))
    favs=lambda:g.evaluate("JSON.parse(localStorage.nailFavs||'[]').map(d=>d.shape+' '+d.art+' '+d.finish+' '+d.c[0]+(d.txt?' '+d.txt:''))")
    g.goto(old.replace('/manakir/','/'));g.wait_for_timeout(5000);g.goto(old);g.wait_for_timeout(6000)
    W="(async()=>[(await navigator.serviceWorker.getRegistrations()).map(r=>new URL(r.scope).pathname),await Promise.all((await caches.keys()).map(async k=>k+' '+(await(await caches.open(k)).keys()).length)),JSON.parse(localStorage.nailFavs||'[]').length])()"
    for i in (1,3):g.click(f'.d:nth-child({i}) .fav')
    g.evaluate("()=>{const f=JSON.parse(localStorage.nailFavs);f.push({...f[0],art:'letter',txt:'SARA',seed:12},{...f[0],art:'pic',pic:'q1',n:'From your photo'});localStorage.nailFavs=JSON.stringify(f)}")
    print('saved at the old address',favs(),g.evaluate(W))
    shutil.rmtree(A+'manakir');shutil.copytree(M+'moved',A+'manakir');t=open(A+'manakir/index.html').read().replace('https://mankirek.github.io/',new);open(A+'manakir/index.html','w').write(t)
    g.goto(old);g.wait_for_timeout(5000);print('landed on',g.url,'(new)' if g.url==new else 'WRONG');print('saved there',favs());g.click('#t-fav');g.wait_for_timeout(2500);print('shown',[x.inner_text().split('\n')[0] for x in g.query_selector_all('#favs .pic')])
    g.click('#favs .d:nth-child(1) .fav');g.wait_for_timeout(400);print('after removing one',len(favs()));g.goto(old);g.wait_for_timeout(4000);print('old link again',g.url==new,len(favs()),'saved')
    q=c.new_page();q.goto(old.replace('/manakir/','/'));q.wait_for_timeout(4000);print('left at the old address',q.evaluate(W),'other site:',q.title())
    for h in ('garbage','%5B%5D',quote(json.dumps([None,{'shape':'constructor','finish':'gloss','c':['#ffffff']*3},{'shape':'oval','finish':'gloss','art':'<img src=x onerror=alert(1)>','c':['#ffffff','#000000','#e8bd62'],'txt':'<b>hello there</b>','len':'9e9','seed':'x'},{'shape':'oval','finish':'gloss','art':'none','c':['red','x','y']}]))):
        c2=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,service_workers='block');k=c2.new_page();k.on('pageerror',lambda e:print('ERR',str(e)[:300]));k.goto(new+'#saved='+h);k.wait_for_timeout(3500);print('odd link:',h[:22],'| cards',k.evaluate("document.querySelectorAll('.d').length"),'| saved',k.evaluate("localStorage.nailFavs"),'| address',k.url==new);c2.close()
    c3=b.new_context(java_script_enabled=False,service_workers='block');k=c3.new_page();k.goto(old);k.wait_for_timeout(2500);print('without scripts lands on',k.url);b.close()
