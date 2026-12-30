import sys,time;sys.path.insert(0,'/home/claude/manakir/test')
from srv import *
from playwright.sync_api import sync_playwright
from PIL import Image
U=f'http://127.0.0.1:{serve()}/manakir/';out='/home/claude/manakir/test/';Z=[(320,568),(360,640),(375,667),(390,844),(430,932),(768,1024),(844,390),(1366,768)]
with sync_playwright() as p:
    b=p.chromium.launch(args=ARGS);S=Image.new('RGB',(1900,1500),'white');x=y=0
    for i,(w,h) in enumerate(Z):
        c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=2,has_touch=w<800,is_mobile=w<800,service_workers='block');g=c.new_page();g.on('pageerror',lambda e:print('ERR',str(e)[:300]))
        g.goto(U);g.wait_for_timeout(4500);v=g.evaluate("(()=>{const V=__t.st().V,c=document.getElementById('cv');return [V.x,V.y,V.x+1200*V.s-c.width,V.y+1800*V.s-c.height].map(v=>Math.round(v/2))})()");print((w,h),'gaps l,t,r,b (should be <=0,<=0,>=0,>=0):',v,'sideways',g.evaluate('document.documentElement.scrollWidth'))
        g.screenshot(path=out+'z.png');m=Image.open(out+'z.png').convert('RGB');m.thumbnail((470,740));S.paste(m,(i%4*475,i//4*750));c.close()
    S.save(out+'sizes.png')
