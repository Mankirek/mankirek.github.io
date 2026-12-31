"""One source, two builds: web/ for the public site, app/ for the copy inside Claude."""
import re,os,shutil,hashlib,json,sys
S='src';JS=['nails.js','designs.js','words.js','suits.js','rooms.js','gl.js','plate.js','lift.js','demo.js','net.js','netrun.js','hands.js','hand.js','live.js','app.js']
SITE=sys.argv[1] if len(sys.argv)>1 else 'https://jadwalakapp.github.io/manakir/'
def cut(h,keep,drop):
    h=re.sub(rf'<!--{drop}-->.*?<!--/{drop}-->\n?','',h,flags=re.S);return re.sub(rf'<!--/?{keep}-->','',h)
def fresh(d):
    shutil.rmtree(d,ignore_errors=True);os.makedirs(d)
def copy(d,L):
    for f in L:
        os.makedirs(os.path.dirname(f'{d}/{f}') or d,exist_ok=True);shutil.copyfile(f'{S}/{f}',f'{d}/{f}')
page=open(f'{S}/index.html').read();FONT=['fonts/'+f for f in sorted(os.listdir(f'{S}/fonts'))];LIGHT=['light/'+f for f in sorted(os.listdir(f'{S}/light'))]
# ---- app
fresh('app');copy('app',JS+['hand.jpg','inflate.js']+FONT+LIGHT);shutil.copytree('ai-app','app/ai');open('app/index.html','w').write(cut(page,'app','web'))
# ---- web
fresh('web');copy('web',JS+['hand.jpg','inflate.js']+FONT+LIGHT);shutil.copytree('ai-web','web/ai')
for f in sorted(os.listdir('extra')):shutil.copyfile('extra/'+f,'web/'+f)
h=cut(page,'web','app');v=hashlib.sha256()
for f in JS+['hand.jpg','inflate.js','manifest.webmanifest']+LIGHT:v.update(open(f'web/{f}','rb').read())
v.update(h.encode());v=v.hexdigest()[:8]
CSP="default-src 'none';script-src 'self' 'wasm-unsafe-eval' blob:;style-src 'self' 'unsafe-inline';img-src 'self' blob: data:;font-src 'self';connect-src 'self' blob:;worker-src 'self';manifest-src 'self';media-src blob:;base-uri 'none';form-action 'none'"
D='Photograph your hand and try any nail shape, color and art on it, before you go to the salon.'
head=f'''<meta http-equiv="Content-Security-Policy" content="{CSP}">
<title>Mankirek | Try a manicure on your own hand</title>
<meta name="description" content="{D}">
<link rel="canonical" href="{SITE}">
<meta property="og:type" content="website"><meta property="og:locale" content="en_US"><meta property="og:site_name" content="Mankirek"><meta property="og:title" content="Mankirek"><meta property="og:image:alt" content="The same hand with gold foil, French and red nails"><meta property="og:description" content="{D}"><meta property="og:url" content="{SITE}"><meta property="og:image" content="{SITE}share.jpg?v=%V%"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#1a1112"><meta name="apple-mobile-web-app-title" content="Mankirek"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-status-bar-style" content="black">
<link rel="manifest" href="manifest.webmanifest?v=%V%"><link rel="icon" href="icon-192.png" type="image/png"><link rel="apple-touch-icon" href="icon-180.png">
<link rel="preload" href="fonts/alexandria-la.woff2" as="font" type="font/woff2" crossorigin>'''
h=h.replace('<title>Mankirek</title>',head.replace('%V%',v),1).replace('<html lang="en">',f'<html lang="en" data-web data-v="?v={v}">',1)
h=re.sub(r'<script src="(\w+\.js)">',rf'<script src="\1?v={v}">',h);open('web/index.html','w').write(h)
small=['./']+[f'{f}?v={v}' for f in JS+['hand.jpg','manifest.webmanifest']+LIGHT]+FONT+['icon-192.png']
sw=open(f'{S}/sw.js').read().replace('%V%',v).replace('/*FILES*/',', '.join(json.dumps(f) for f in small));open('web/sw.js','w').write(sw)
for r,_,F in os.walk('.'):
    if r.startswith(('./web','./app')):
        for f in F:os.chmod(os.path.join(r,f),0o644)
# ---- moved: what stays at the old address once the site has its own, so links already sent keep working
fresh('moved');open('moved/index.html','w').write(f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Mankirek</title>
<noscript><meta http-equiv="refresh" content="0;url={SITE}"></noscript><link rel="canonical" href="{SITE}"><meta property="og:title" content="Mankirek"><meta property="og:description" content="{D}"><meta property="og:image" content="{SITE}share.jpg">
<script>/* go to the new address and take along the designs saved here; the new site takes them once */
(function(){{var f=[],jobs=[];try{{f=JSON.parse(localStorage.nailFavs||'[]').filter(function(d){{return d&&d.art!='pic'}}).slice(0,200)}}catch(e){{}}
/* first clear what this folder kept on the phone, and nothing of the other site at this address */
try{{jobs=[navigator.serviceWorker.getRegistration().then(function(r){{return r&&r.scope==new URL('./',location.href).href&&r.unregister()}}),caches.keys().then(function(k){{return Promise.all(k.filter(function(x){{return !x.indexOf('manakir-')}}).map(function(x){{return caches.delete(x)}}))}})]}}catch(e){{}}
Promise.race([Promise.all(jobs).catch(function(){{}}),new Promise(function(r){{setTimeout(r,800)}})]).then(function(){{location.replace('{SITE}'+(f.length?'#saved='+encodeURIComponent(JSON.stringify(f)):''))}})}})()</script>
</head><body style="font:18px/1.6 Tahoma,sans-serif;text-align:center;padding:40px 20px"><p>Mankirek has its own address now.</p><p><a href="{SITE}">Open Mankirek</a></p></body></html>
''')
open('moved/sw.js','w').write('''/* The site moved: clear what this address kept on the phone and step aside. Touches only its own store. */
addEventListener('install', () => skipWaiting());
addEventListener('activate', e => e.waitUntil((async () => { for (const k of await caches.keys()) if (k.startsWith('manakir-')) await caches.delete(k); await registration.unregister() })()));
''')
n=lambda d:sum(os.path.getsize(os.path.join(r,f)) for r,_,F in os.walk(d) for f in F)
print('version',v,'web',n('web'),'app',n('app'),'first page',sum(os.path.getsize('web/'+f.split('?')[0]) for f in small if f!='./')+len(h.encode()))
