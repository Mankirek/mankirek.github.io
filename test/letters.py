"""Names on the nails: is the word read in the right order, on either hand, in English and in Arabic?"""
import sys,time;sys.path.insert(0,'/home/claude/manakir/test')
import srv
srv.ROOT='/home/claude'
from playwright.sync_api import sync_playwright
from PIL import Image
import base64,io
U=f'http://127.0.0.1:{srv.serve()}/';out='/home/claude/manakir/test/en/'
shots=[('demo',None,'NOOR','all'),('demo2',None,'SARAH','all'),('demo3',None,'نور','all'),('demo4',None,'LOVE','one')]
with sync_playwright() as p:
    b=p.chromium.launch(args=srv.ARGS);c=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,service_workers='block');g=c.new_page();g.on('pageerror',lambda e:print('ERR',str(e)[:400]))
    g.goto(U+'manakir/web/index.html');g.wait_for_timeout(5000);S=[]
    def pic():
        g.evaluate("document.getElementById('outi').removeAttribute('src');document.getElementById('save').click()");
        for _ in range(80):
            u=g.evaluate("document.getElementById('outi').src")
            if u.startswith('data:'):break
            g.wait_for_timeout(100)
        g.evaluate("document.getElementById('out').close()");return Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGB')
    def wear(t,pat):g.evaluate("([t,p])=>__t.set({shape:'almond',len:.32,c:['#4c0a18','#e8bd62','#e8bd62'],finish:'gloss',art:'letter',pat:p,txt:t,swap:0,acc:0,sheer:0,seed:3,n:undefined})",[t,pat]);g.wait_for_timeout(1500)
    for t,q in (('NOOR','all'),('LOVE','one'),('نور','all')):wear(t,q);S.append(pic())
    for f in sys.argv[1:]:
        g.evaluate("async u=>{await __t.use(await(await fetch(u)).blob())}",U+f);print(f,g.evaluate("__t.st().nails.map(n=>[n.f,n.h,Math.round(n.x),Math.round(n.y),+n.a.toFixed(2)])"))
        for t in ('SARAH','LOVE','سارة'):wear(t,'all');S.append(pic())
    w=430;H=max(int(m.height*w/m.width) for m in S);C=4 if not sys.argv[1:] else 3;R=(len(S)+C-1)//C;T=Image.new('RGB',(C*(w+8),R*(H+8)),'white')
    for i,m in enumerate(S):T.paste(m.resize((w,int(m.height*w/m.width)),Image.LANCZOS),(i%C*(w+8),i//C*(H+8)))
    T.save(out+'letters.png');print(T.size)
