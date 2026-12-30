"""Every screen of the English site on a phone: pictures of each, and a search for anything still in Arabic or cut off."""
import sys,time;sys.path.insert(0,'/home/claude/manakir/test')
from srv import *
from playwright.sync_api import sync_playwright
W=int(sys.argv[1]) if len(sys.argv)>1 else 390;H=int(sys.argv[2]) if len(sys.argv)>2 else 844
U=f'http://127.0.0.1:{serve()}/manakir/';out='/home/claude/manakir/test/en/';import os;os.makedirs(out,exist_ok=True)
LOOK="""()=>{const A=/[\\u0600-\\u06ff]/,bad=[],cut=[];for(const e of document.querySelectorAll('*')){for(const a of e.attributes||[])if(A.test(a.value))bad.push(e.tagName+'@'+a.name+': '+a.value.slice(0,60));for(const n of e.childNodes)if(n.nodeType==3&&A.test(n.data)&&e.tagName!='SCRIPT'&&e.tagName!='STYLE')bad.push(e.tagName+': '+n.data.slice(0,60));
 const r=e.getBoundingClientRect();if(!r.width||e.closest('[hidden]')||!e.offsetParent)continue;if(/^(BUTTON|A|B|SPAN|P|LABEL|H1|H2|OUTPUT)$/.test(e.tagName)&&e.textContent.trim()){if(e.scrollWidth>e.clientWidth+1&&getComputedStyle(e).display!='inline')cut.push('clipped '+e.tagName+'#'+e.id+' '+e.textContent.trim().slice(0,40)+' '+e.scrollWidth+'>'+e.clientWidth);const s=e.closest('.row,#tabs');if(!s&&(r.right>innerWidth+1||r.left<-1))cut.push('off screen '+e.tagName+'#'+e.id+' '+e.textContent.trim().slice(0,40)+' '+Math.round(r.left)+'..'+Math.round(r.right))}}return {bad:[...new Set(bad)],cut:[...new Set(cut)],side:document.documentElement.scrollWidth,tabs:(t=>t.scrollWidth+'/'+t.clientWidth)(document.getElementById('tabs')),docks:[...document.querySelectorAll('.dock')].filter(d=>d.offsetParent).map(d=>{const k=[...d.children].filter(e=>e.offsetParent).map(e=>e.getBoundingClientRect());return Math.round(k[0].left)+'..'+Math.round(k[k.length-1].right)}).join(),head:[...document.querySelectorAll('#stage header>*')].filter(e=>e.offsetParent).map(e=>Math.round(e.getBoundingClientRect().left)).join()}}"""
with sync_playwright() as p:
    b=p.chromium.launch(args=ARGS+['--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream']);c=b.new_context(viewport={'width':W,'height':H},device_scale_factor=2,has_touch=True,is_mobile=True,service_workers='block');g=c.new_page()
    g.on('pageerror',lambda e:print('ERR',str(e)[:500]));g.on('console',lambda m:print('C',m.type,m.text[:300]) if m.type=='error' else None)
    def wait(x,ms=150000):
        t=time.time()
        while not g.evaluate(x):
            if time.time()-t>ms/1000:raise SystemExit('TIMEOUT '+x)
            g.wait_for_timeout(120)
    def look(n):
        g.screenshot(path=f'{out}{W}-{n}.png');r=g.evaluate(LOOK);print(n.ljust(10),'arabic',r['bad'] or 'none','| cut',r['cut'] or 'none','| width',r['side'],'tabs',r['tabs'],'dock',r['docks'],'head',r['head'])
    g.goto(U);wait("document.querySelectorAll('.d').length>3");g.wait_for_timeout(6000);look('open');print('title',g.title(),'| dir',g.evaluate("getComputedStyle(document.documentElement).direction"),'| lang',g.evaluate('document.documentElement.lang'))
    for t in ('shape','color','finish','art','fav'):g.click('#t-'+t);g.wait_for_timeout(3500);look(t)
    g.click('#info');g.wait_for_timeout(500);look('about');g.click('#aboutx')
    g.click('#t-feed');g.set_input_files('#cam','/home/claude/t/ref12.jpg');g.wait_for_timeout(350);look('loading');wait("document.getElementById('load').hidden");g.wait_for_timeout(6000);look('found');print('msg:',g.evaluate("document.getElementById('msg').textContent"),'| why:',g.evaluate("document.getElementById('why').textContent"))
    g.click('#fix');g.wait_for_timeout(500);look('adjust');g.evaluate("document.querySelector('#fixbar [data-x=ok]').click()")
    g.fill('#wish','red hearts on white');g.click('#wishgo');g.wait_for_timeout(5000);look('search')
    g.click('.d:nth-child(1) .fav');g.click('#save');wait("document.getElementById('out').open");g.wait_for_timeout(600);look('save');g.click('#outx')
    b.close()
