import sys,time,base64,glob;sys.path.insert(0,'/home/claude/manakir/test')
import srv;srv.ROOT='/home/claude'
from playwright.sync_api import sync_playwright
from PIL import Image
U=f'http://127.0.0.1:{srv.serve()}/';fs=[f.replace('/home/claude/','') for f in sorted(glob.glob('/home/claude/t/imgs/*'))];H='manakir/src/hand.jpg'
P=[tuple(a.split('>')) for a in sys.argv[2:]];g_=lambda k:H if k=='h' else fs[int(k)] if k.isdigit() else k
with sync_playwright() as p:
    b=p.chromium.launch(args=srv.ARGS);c=b.new_context(viewport={'width':390,'height':760},device_scale_factor=2,service_workers='block');g=c.new_page();g.on('pageerror',lambda e:print('ERR',str(e)[:700]));g.on('console',lambda m:print('C',m.text[:700]) if m.type=='error' else None)
    g.goto(U+'manakir/web/index.html');g.wait_for_timeout(3500);S=Image.new('RGB',(len(P)*430,1290),'white');cur=None
    for i,(r,t) in enumerate(P):
        if t!=cur:g.evaluate("async u=>{await __t.use(await(await fetch(u)).blob())}",U+g_(t));cur=t
        t0=time.time();d=g.evaluate("async u=>{document.getElementById('outi').src='';await __t.copyFrom(await(await fetch(u)).blob());const s=__t.st().des,o=document.getElementById('outi');const T=[];if(s.pic)for(const f of [0,1,2,3,4]){const c=LIFT.tex(s.pic,f);T.push(c?c.toDataURL():null)}document.getElementById('save').click();for(let i=0;i<120&&!o.src.startsWith('data:');i++)await new Promise(r=>setTimeout(r,100));const q=o.src;document.getElementById('out').close();return [s,q,T,LIFT.log()]}",U+g_(r));print(r,'>',t,round(time.time()-t0,1),'s',{k:d[0][k] for k in('shape','len','c','finish','art')},d[3])
        def im(u,n):open(n,'wb').write(base64.b64decode(u.split(',')[1]));return Image.open(n).convert('RGB')
        a=Image.open('/home/claude/'+g_(r)).convert('RGB');a.thumbnail((420,420));S.paste(a,(i*430,0));q=im(d[1],'/tmp/o.jpg');q.thumbnail((420,640));S.paste(q,(i*430,650))
        x=0
        for k,u in enumerate(d[2]):
            if u:m=im(u,'/tmp/t.png');m.thumbnail((80,210));S.paste(m,(i*430+x*84,428));x+=1
    S.save(sys.argv[1])
