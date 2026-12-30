import sys,glob;sys.path.insert(0,'/home/claude/manakir/test')
import srv;srv.ROOT='/home/claude'
from playwright.sync_api import sync_playwright
U=f'http://127.0.0.1:{srv.serve()}/';fs=[f.replace('/home/claude/','') for f in sorted(glob.glob('/home/claude/t/imgs/*'))]
with sync_playwright() as p:
    b=p.chromium.launch(args=srv.ARGS);g=b.new_context(viewport={'width':390,'height':760},service_workers='block').new_page();g.goto(U+'manakir/web/index.html');g.wait_for_timeout(3500)
    for k in sys.argv[1:]:
        u='manakir/src/hand.jpg' if k=='h' else fs[int(k)]
        r=g.evaluate("async u=>{await __t.use(await(await fetch(u)).blob());return __t.st().nails.filter(n=>n.prof).map(n=>{const w=n.prof.map(p=>(p[1]-p[0])/2),m=Math.max(...w.slice(12,28));return [n.f,+(n.L/n.W).toFixed(2),+(n.phi||0).toFixed(2),[24,28,32,34,36,38,39,40].map(i=>+(w[i]/m).toFixed(2))]})}",U+u)
        print('photo',k)
        for q in r:print('  ',*q)
