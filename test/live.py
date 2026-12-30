import sys,time;sys.path.insert(0,'/home/claude/manakir/test')
from srv import *
from playwright.sync_api import sync_playwright
from PIL import Image
U=f'http://127.0.0.1:{serve()}/manakir/';out='/home/claude/manakir/test/';clip=sys.argv[1]
with sync_playwright() as p:
    b=p.chromium.launch(args=ARGS+['--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream',f'--use-file-for-fake-video-capture={clip}']);c=b.new_context(viewport={'width':390,'height':760},device_scale_factor=2,has_touch=True,is_mobile=True,service_workers='block',permissions=['camera']);g=c.new_page()
    g.on('pageerror',lambda e:print('ERR',str(e)[:700]));g.on('console',lambda m:print('C',m.text[:700]) if m.type=='error' else None)
    g.goto(U);g.wait_for_timeout(4000);g.screenshot(path=out+'l0.png');g.click('#go');t=time.time()
    while not g.evaluate('LIVE.on') and time.time()-t<60:g.wait_for_timeout(200)
    print('live after',round(time.time()-t,1),'s');sh=['l0.png']
    for i,w in enumerate((4000,5000,2500,2500,2500)):
        g.wait_for_timeout(w)
        if i==2:g.evaluate("__t.set({finish:'gloss',art:'none',c:['#f7f0ea','#ffffff','#e8bd62'],shape:'coffin',len:.45,pat:'all'})");g.wait_for_timeout(800)
        g.screenshot(path=out+f'l{i+1}.png');sh.append(f'l{i+1}.png');print('frames',g.evaluate('LIVE.frames'),'rate',round(g.evaluate('LIVE.rate'),1),'nails',g.evaluate('LIVE.seen'),'ms',{k:round(v) for k,v in g.evaluate('LIVE.cost').items()},'|',g.inner_text('#msg') if not g.evaluate("document.getElementById('msg').hidden") else '')
    g.click('#grab');g.wait_for_timeout(1500);t=time.time()
    while not g.evaluate("document.getElementById('load').hidden") and time.time()-t<90:g.wait_for_timeout(300)
    g.wait_for_timeout(3000);g.screenshot(path=out+'l6.png');sh.append('l6.png');print('caught: nails',g.evaluate('__t.st().nails.length'),'live',g.evaluate('LIVE.on'))
    S=Image.new('RGB',(len(sh)*300,590),'white')
    for i,f in enumerate(sh):m=Image.open(out+f).convert('RGB');m.thumbnail((295,585));S.paste(m,(i*300,0))
    S.save(out+'live.png')
