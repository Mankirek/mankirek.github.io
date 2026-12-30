"""Pictures of what a few searches bring, with their names under them: python3 test/wishes.py "red hearts" "pink aura" ..."""
import sys,time;sys.path.insert(0,'/home/claude/manakir/test')
from srv import *
from playwright.sync_api import sync_playwright
from PIL import Image,ImageDraw,ImageFont
U=f'http://127.0.0.1:{serve()}/manakir/';out='/home/claude/manakir/test/en/';Q=sys.argv[1:];rows=[]
with sync_playwright() as p:
    b=p.chromium.launch(args=ARGS);c=b.new_context(viewport={'width':1366,'height':2400},device_scale_factor=1,service_workers='block');g=c.new_page();g.on('pageerror',lambda e:print('ERR',str(e)[:500]));g.goto(U);g.wait_for_timeout(5000)
    for q in Q:
        g.evaluate("document.getElementById('feed').textContent=''");g.fill('#wish',q);g.click('#wishgo');g.wait_for_timeout(4200);R=[]
        for i in range(6):
            e=g.query_selector_all('#feed .d')[i];e.screenshot(path='/tmp/c.png');R.append(Image.open('/tmp/c.png').convert('RGB'))
        rows.append((q,R,g.inner_text('#msg'),g.input_value('#txt')))
W=214;H=330;S=Image.new('RGB',(6*W+10,len(rows)*(H+26)),'white');d=ImageDraw.Draw(S);f=ImageFont.load_default(17)
for j,(q,R,m,t) in enumerate(rows):
    d.text((6,j*(H+26)+4),f'"{q}"   {t and "letters: "+t}',fill='black',font=f)
    for i,r in enumerate(R):r.thumbnail((W-6,H));S.paste(r,(i*W+5,j*(H+26)+26))
S.save(out+'wishes.png');print(S.size,rows[0][2])
