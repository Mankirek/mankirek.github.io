"""Paint sets on real hands with the site itself, then ask it to find those painted nails again: does old nail art fool it?"""
import sys,time,json,glob,os;sys.path.insert(0,'/home/claude/manakir/test')
import srv
srv.ROOT='/home/claude'
from playwright.sync_api import sync_playwright
import numpy as np
D=sys.argv[1] if len(sys.argv)>1 else 'manakir/web';K=[int(k) for k in (sys.argv[2] if len(sys.argv)>2 else '1,5,8,20,24,28,33,40').split(',')]
SETS=[dict(shape='oval',len=.06,c=['#edd3c8','#1d4d3a','#e8bd62'],finish='gloss',art='vine',pat='all',swap=0,acc=0,sheer=.3,seed=3),dict(shape='almond',len=.2,c=['#dcb088','#6b3f22','#140d0a'],finish='gloss',art='leopard',pat='all',swap=0,acc=0,sheer=0,seed=8),dict(shape='squoval',len=.15,c=['#f1ddd3','#ffffff','#e8bd62'],finish='gloss',art='french',pat='all',swap=0,acc=0,sheer=.35,seed=4),dict(shape='oval',len=.1,c=['#f7f0ea','#d96c84','#f2c14e'],finish='gloss',art='daisies',pat='all',swap=0,acc=0,sheer=0,seed=11),dict(shape='almond',len=.25,c=['#0f2e26','#e8bd62','#e8bd62'],finish='gloss',art='foil',pat='all',swap=0,acc=0,sheer=0,seed=5)]
fs=sorted(glob.glob('/home/claude/t/imgs/*'));U=f'http://127.0.0.1:{srv.serve()}/'
with sync_playwright() as p:
    b=p.chromium.launch(args=srv.ARGS);c=b.new_context(viewport={'width':390,'height':700},service_workers='block',bypass_csp=True);g=c.new_page();g.on('pageerror',lambda e:print('ERR',str(e)[:300]))
    g.goto(U+D+'/index.html');g.wait_for_timeout(4000);g.evaluate("()=>{document.getElementById('t-fav').click()}")
    tot={};rat=[];lr=[]
    for k in K:
        f=fs[k].replace('/home/claude/','');A=g.evaluate("async u=>{await __t.use(await(await fetch(u)).blob());return __t.st().nails.map(n=>[n.x,n.y,n.a,n.W,n.L])}",U+f)
        for d in SETS:
            r=g.evaluate("""async([u,d])=>{ if(!window.__src||window.__src.u!=u){await __t.use(await(await fetch(u)).blob());const s=__t.st();window.__src={u,c:null,n:s.nails.map(n=>({...n}))}}
              await __t.use(await(await fetch(u)).blob());__t.set(d);await new Promise(r=>setTimeout(r,500));
              const A=__t.st().nails.map(n=>({x:n.x,y:n.y,a:n.a,W:n.W,L:NAIL.total({b:n.L/n.W},d)*n.W}));document.getElementById('save').click();const o=document.getElementById('outi');o.src='';for(let i=0;i<100&&!o.src.startsWith('data:');i++)await new Promise(r=>setTimeout(r,100));document.getElementById('out').close();
              const b=await(await fetch(o.src)).blob(),im=await createImageBitmap(b),k=im.width/__t.size()[0];await __t.use(b);const s=__t.st(),q=__t.size()[0]/im.width*k;return [A.map(n=>[n.x*q,n.y*q,n.a,n.W*q,n.L*q]),s.nails.map(n=>[n.x,n.y,n.a,n.W,n.L])]}""",[U+f,d])
            A,B=r;hit=0
            for x,y,a,w,l in A:
                cx,cy=x+np.cos(a)*l/2,y+np.sin(a)*l/2;m=[n for n in B if np.hypot(n[0]+np.cos(n[2])*n[4]/2-cx,n[1]+np.sin(n[2])*n[4]/2-cy)<w*.6]
                if m:
                    n=min(m,key=lambda n:np.hypot(n[0]+np.cos(n[2])*n[4]/2-cx,n[1]+np.sin(n[2])*n[4]/2-cy));rat.append(n[3]/w);lr.append(n[4]/l);hit+=.72<n[3]/w<1.35 and .6<n[4]/l<1.5
            t=tot.setdefault(d['art'],[0,0,0]);t[0]+=len(A);t[1]+=hit;t[2]+=max(0,len(B)-len(A))
        print(k,{a:f'{v[1]}/{v[0]}' for a,v in tot.items()},flush=True)
    n=sum(v[0] for v in tot.values());h=sum(v[1] for v in tot.values());rat=np.array(rat);lr=np.array(lr);print(D,'right size and place:',h,'of',n,f'({h/n:.0%})','| extra',sum(v[2] for v in tot.values()),'| tiny',int((rat<.6).sum()),'| width',np.percentile(rat,[10,50,90]).round(2),'length',np.percentile(lr,[10,50,90]).round(2))
