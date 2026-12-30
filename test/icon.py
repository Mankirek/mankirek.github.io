import threading,http.server,base64,io
from playwright.sync_api import sync_playwright
from PIL import Image
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
    def __init__(s,*a,**k):super().__init__(*a,directory='/home/claude/manakir',**k)
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),Q);threading.Thread(target=s.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);g=b.new_page(viewport={'width':1024,'height':1024});g.on('pageerror',lambda e:print('ERR',str(e)[:500]));g.on('console',lambda m:print('C',m.text[:300]) if m.type=='error' else None)
    g.route('**/light/*',lambda r:r.continue_(url=r.request.url.replace('/test/light/','/src/light/')))
    g.goto(f'http://127.0.0.1:{s.server_port}/test/icon.html');g.wait_for_function('window.done',timeout=60000);d=g.evaluate('done')
im=Image.open(io.BytesIO(base64.b64decode(d.split(',')[1]))).convert('RGB');im.save('/home/claude/manakir/test/icon-1024.png')
for n in(180,192,512):im.resize((n,n),Image.LANCZOS).save(f'/home/claude/manakir/extra/icon-{n}.png',optimize=True)
