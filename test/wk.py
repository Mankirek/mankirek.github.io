import sys,time,os,subprocess,json,base64,urllib.request;sys.path.insert(0,'/home/claude/manakir/test')
from srv import *
ENV={k:v for k,v in os.environ.items() if 'proxy' not in k.lower()};ENV.update(DISPLAY=':77',WEBKIT_DISABLE_SANDBOX_THIS_IS_DANGEROUS='1',LIBGL_ALWAYS_SOFTWARE='1',NO_PROXY='*')
x=subprocess.Popen(['Xvfb',':77','-screen','0','460x900x24'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
w=subprocess.Popen(['dbus-run-session','--','/usr/bin/WebKitWebDriver','--port=4455','--host=127.0.0.1'] if os.path.exists('/usr/bin/dbus-run-session') else ['/usr/bin/WebKitWebDriver','--port=4455','--host=127.0.0.1'],env=ENV,stdout=open('/tmp/wk.log','w'),stderr=subprocess.STDOUT);time.sleep(1.5)
op=urllib.request.build_opener(urllib.request.ProxyHandler({}));U=f'http://127.0.0.1:{serve()}/manakir/';out='/home/claude/manakir/test/'
def q(m,p,b=None,t=300):
    r=urllib.request.Request('http://127.0.0.1:4455'+p,method=m,data=None if b is None else json.dumps(b).encode(),headers={'Content-Type':'application/json'})
    try:return json.loads(op.open(r,timeout=t).read())['value']
    except urllib.error.HTTPError as e:raise SystemExit('HTTP '+str(e.code)+' '+e.read().decode()[:600])
S=None
try:
    v=q('POST','/session',{'capabilities':{'alwaysMatch':{'webkitgtk:browserOptions':{'binary':'/usr/lib/aarch64-linux-gnu/webkit2gtk-4.1/MiniBrowser','args':['--automation']}}}});S='/session/'+v['sessionId'];print(v['capabilities'].get('browserName'),v['capabilities'].get('browserVersion'))
    q('POST',S+'/timeouts',{'script':280000,'pageLoad':60000});q('POST',S+'/window/rect',{'x':0,'y':0,'width':440,'height':880})
    js=lambda c:q('POST',S+'/execute/sync',{'script':c,'args':[]});aj=lambda c:q('POST',S+'/execute/async',{'script':c,'args':[]})
    def shot(n):open(out+n,'wb').write(base64.b64decode(q('GET',S+'/screenshot')))
    q('POST',S+'/url',{'url':U});time.sleep(9);print('ua',js('return navigator.userAgent'));print('graphics',js('return GLN.ok'),'webgl2',js("return !!document.createElement('canvas').getContext('webgl2')"),'cards',js("return document.querySelectorAll('.d').length"));shot('k0.png')
    print('found',aj("const cb=arguments[0];(async()=>{const t=performance.now();const b=await(await fetch('hand.jpg'+VER)).blob();await __t.use(b);return [__t.st().nails.length,Math.round(performance.now()-t),document.getElementById('msg').textContent,document.getElementById('lt').textContent]})().then(cb,e=>cb('ERR '+e+' '+(e&&e.stack)))"));time.sleep(6);shot('k1.png')
    js("document.getElementById('wish').value='navy with gold stars';document.getElementById('wishgo').click()");time.sleep(6);shot('k2.png')
    print('live button hidden',js("return document.getElementById('go').hidden"),'copy',aj("const cb=arguments[0];(async()=>{const b=await(await fetch('hand.jpg'+VER)).blob();await __t.copyFrom(b);const d=__t.st().des;return [d.art,d.shape,d.len,d.c]})().then(cb,e=>cb('ERR '+e+' '+(e&&e.stack)))"));time.sleep(4);shot('k4.png')
    js("document.getElementById('save').click()");time.sleep(4);print('save open',js("return document.getElementById('out').open"),js("return [document.getElementById('share').hidden,document.getElementById('dl').hidden,document.getElementById('outp').textContent]"));shot('k3.png')
finally:
    if S:
        try:q('DELETE',S,t=10)
        except BaseException:pass
    w.terminate();x.terminate()
