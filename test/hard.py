import sys,time;sys.path.insert(0,'/home/claude/manakir/test')
from srv import *
from playwright.sync_api import sync_playwright
U=f'http://127.0.0.1:{serve()}/manakir/';out='/home/claude/manakir/test/'
IOS='Mozilla/5.0 (iPhone; CPU iPhone OS 15_8 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.6 Mobile/15E148 Safari/604.1'
IG='Mozilla/5.0 (Linux; Android 13; SM-A135F; wv) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/138.0 Mobile Safari/537.36 Instagram 390.0.0'
with sync_playwright() as p:
    b=p.chromium.launch(args=ARGS)
    def page(ua,init=''):
        c=b.new_context(viewport={'width':375,'height':667},device_scale_factor=2,has_touch=True,is_mobile=True,user_agent=ua,service_workers='block');g=c.new_page()
        g.on('pageerror',lambda e:print('ERR',str(e)[:500]));g.on('console',lambda m:print('C',m.type,m.text[:300]) if m.type=='error' else None);got=[];g.on('request',lambda r:got.append(r.url.split('/')[-1]) if '/ai/' in r.url else None)
        if init:g.add_init_script(init)
        return g,got
    def W(g,x,ms=150000):
        t=time.time()
        while not g.evaluate(x):
            if time.time()-t>ms/1000:raise SystemExit('TIMEOUT '+x)
            g.wait_for_timeout(120)
    # an iPhone too old to unzip by itself or to run the fast build
    g,got=page(IOS,"""delete window.DecompressionStream;const v=WebAssembly.validate,i=WebAssembly.instantiate,s=b=>b instanceof Uint8Array&&b.length==29&&b[25]==253;WebAssembly.validate=b=>s(b)?false:v.call(WebAssembly,b);WebAssembly.instantiate=(b,m)=>s(b)?Promise.reject(new Error('no simd')):i.call(WebAssembly,b,m);
    navigator.canShare=d=>!!d.files;navigator.share=async d=>{window.shared=d.files[0].name+' '+d.files[0].type+' '+d.files[0].size}""")
    g.goto(U);W(g,"document.querySelectorAll('.d').length>3");g.set_input_files('#cam','/home/claude/t/ref12.jpg');g.wait_for_timeout(500);W(g,"document.getElementById('load').hidden");print('old iPhone: nails',g.evaluate('__t.st().nails.length'),sorted(got))
    g.click('#save');W(g,"document.getElementById('out').open",20000);print('old iPhone save: share',not g.evaluate("document.getElementById('share').hidden"),'download',not g.evaluate("document.getElementById('dl').hidden"),'|',g.inner_text('#outp'));g.click('#share');g.wait_for_timeout(300);print('shared',g.evaluate('window.shared'));g.screenshot(path=out+'h0.png');g.close()
    # inside Instagram, and the internet drops half way
    g,got=page(IG);g.goto(U);W(g,"document.querySelectorAll('.d').length>3");bad=[True];g.route('**/ai/joints.bin',lambda r:r.abort() if bad[0] else r.continue_())
    g.set_input_files('#cam','/home/claude/t/ref12.jpg');g.wait_for_timeout(500);W(g,"!document.getElementById('again').hidden||document.getElementById('load').hidden",60000);g.screenshot(path=out+'h1.png');print('internet drop:',g.inner_text('#lt'),'| tries',got.count('joints.bin'));bad[0]=False;g.click('#again');g.wait_for_timeout(500);W(g,"document.getElementById('load').hidden");print('after retry: nails',g.evaluate('__t.st().nails.length'))
    g.click('#save');W(g,"document.getElementById('out').open",20000);print('Instagram save: share',not g.evaluate("document.getElementById('share').hidden"),'download',not g.evaluate("document.getElementById('dl').hidden"),'|',g.inner_text('#outp'));g.screenshot(path=out+'h2.png')
    g.close()
    # no graphics at all
    g,got=page(IG,"const o=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(t,...a){return /webgl/.test(t)?null:o.call(this,t,...a)}");g.goto(U);W(g,"document.querySelectorAll('.d').length>3");g.wait_for_timeout(3000);g.screenshot(path=out+'h3.png');print('no graphics: page alive',g.evaluate('GLN.ok'))
