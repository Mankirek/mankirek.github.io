import sys,time;sys.path.insert(0,'/home/claude/manakir/test')
import srv;srv.ROOT='/home/claude'
from playwright.sync_api import sync_playwright
U=f'http://127.0.0.1:{srv.serve()}/';D=sys.argv[1]
with sync_playwright() as p:
    b=p.chromium.launch(args=srv.ARGS);c=b.new_context(viewport={'width':390,'height':760},device_scale_factor=2,service_workers='block');g=c.new_page();g.on('pageerror',lambda e:print('ERR',str(e)[:500]));g.on('console',lambda m:print('C',m.text[:400]) if m.type=='error' else None)
    g.goto(U+D+'/index.html');g.wait_for_timeout(3500)
    for f in sys.argv[2:]:
        t=time.time();r=g.evaluate("async u=>{await __t.use(await(await fetch(u)).blob());return [__t.st().nails.map(n=>[n.f,Math.round(n.W),Math.round(n.L),+(n.L/n.W).toFixed(2),n.polished?'polished':'bare',n.prof?'traced':'']),__t.suit()&&[__t.suit().say,__t.suit().ita|0,__t.suit().hue|0,+(__t.suit().r).toFixed(2),__t.suit().slim&&+__t.suit().slim.toFixed(1)]]}",U+f);print(f,round(time.time()-t,1),'s',*r[0],r[1],sep='\n  ')
        g.wait_for_timeout(2500);g.screenshot(path=f'/home/claude/manakir/test/one_{f.split("/")[-1][:8]}.png')
