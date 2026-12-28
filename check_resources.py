"""Combined local checks. Pass the separate book checkout to verify cross-site targets."""
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from threading import Thread
from pathlib import Path
from urllib.parse import urlsplit
import sys,json
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
root=Path(__file__).resolve().parent
dist=root/'dist'
book=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else None
live='--published' in sys.argv
class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(dist)))
Thread(target=server.serve_forever,daemon=True).start()
host='https://mshams8.github.io' if live else 'http://127.0.0.1:'+str(server.server_port)
paths=['/tools/','/research/data-centers/','/challenges/','/collaborate/']
if book:
    targets=set()
    for path in paths:
        for a in BeautifulSoup((dist/path.strip('/')/'index.html').read_text('utf8'),'html.parser').select('a[href^="/data-center-grid-integration/"]'):
            u=urlsplit(a['href'])
            f=book/u.path.removeprefix('/data-center-grid-integration/')
            if f.is_dir():f=f/'index.html'
            assert f.is_file(),f
            if u.fragment:assert BeautifulSoup(f.read_text('utf8'),'html.parser').find(id=u.fragment),(f,u.fragment)
            targets.add(a['href'])
    print(len(targets),'book routes verified',flush=True)
    doc=BeautifulSoup((book/'updates.html').read_text('utf8'),'html.parser')
    for v,n in [('2.8','25593363'),('2.9','25683893'),('2.10','25688018')]:
        h=next(t for t in doc.select('h2') if t.text.startswith('Book '+v+' '))
        assert h.find_next('p').select_one('a[href*="doi.org"]')['href'].endswith(n)
proof=root/'qa'
proof.mkdir(exist_ok=True)
errors=[]
def check(page):
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),(page.url,page.viewport_size)
    assert page.locator('h1').count()==1
def goto(p,path):
    assert p.goto(host+path+('&' if '?' in path else '?')+'qa=1',wait_until='domcontentloaded').ok
    check(p)
with sync_playwright() as api:
    b=api.chromium.launch()
    for width in [390,1440,320,768,1024]:
        mobile=width<600
        context=b.new_context(viewport={'width':width,'height':850},is_mobile=mobile,has_touch=mobile)
        context.route('**/*',lambda r:r.continue_() if r.request.url.startswith(host+'/') else r.abort())
        p=context.new_page()
        p.set_default_timeout(15000 if live else 5000)
        p.on('pageerror',lambda ex:errors.append(str(ex)))
        p.on('response',lambda r:errors.append(r.url) if r.status>=400 else None)
        for path in paths+['/','/learn/','/research/']:
            goto(p,path)
            if width in [1440,390]:p.screenshot(path=proof/f'{width}-{path.strip("/").replace("/","-") or "home"}.png')
            if path in paths[:2]:
                assert p.locator('article:visible').count()==(16 if path==paths[0] else 8)
                queries = ['PSS/E','PSSE','PERC 2','PERC-1','CMLD','PSCAD','storage'] if path=='/tools/' else ['planning','recovery','ride through']
                for term in queries:
                    p.locator('#filter input').fill(term)
                    n=p.locator('article:visible').count()
                    assert n>0 and (path!='/tools/' or n==1), (term,n)
                p.locator('#filter input').fill('unlikely-keyword')
                assert p.locator('article:visible').count()==0
                p.locator('#filter button').click()
                p.wait_for_selector('article')
                p.locator('select[name=topic]').select_option(index=1)
                assert p.locator('article:visible').count()>0
                p.locator('#filter button').click()
                p.wait_for_timeout(60)
                p.locator('select[name=type]').select_option(index=1)
                assert p.locator('article:visible').count()>0
            if path=='/':
                if p.locator('.ms-menu').is_visible():p.locator('.ms-menu').click()
                if mobile:
                    p.evaluate("window.dispatchEvent(new PageTransitionEvent('pageshow',{persisted:false}))")
                    assert p.locator('.ms-menu').get_attribute('aria-expanded')=='true'
                p.locator('#ms-links summary',has_text='Learning').click()
                assert p.locator('#ms-links a',has_text='Engineering tools').is_visible()
                p.keyboard.press('Escape')
                check(p)
        if width in [390,1440]:
            goto(p,'/challenges/?case=opening')
            for case,key,answer in zip(['opening','recovery','reserve','voltage','delay','isolation'],[1,0,1,0,1,0],[1,0,2,2,0,1]):
                p.locator('#picker select').select_option(case)
                c=p.locator('.case:visible')
                assert c.get_attribute('id')==case
                assert 'case='+case in p.url and 'qa=1' in p.url
                assert c.locator('svg').get_attribute('aria-label')
                assert c.locator('svg').evaluate("""svg=>Array.from(svg.querySelectorAll('text')).every(t=>{
                    const b=t.getBBox(), r=t.previousElementSibling;
                    if(b.x<0 || b.x+b.width>340)return false;
                    if(!r||r.tagName!=='rect')return true;
                    const box=r.getBBox();
                    return b.x>=box.x && b.x+b.width<=box.x+box.width;
                })"""),case
                if not live and width==390:
                    c.locator('svg').screenshot(path=proof/f'diagram-{case}.png')
                for rec,value,success in [(key,answer,True),(key,(answer+1)%3,False),(1-key,'unknown',True),(1-key,answer,False)]:
                    c.locator('[data-record]').nth(rec).click()
                    assert c.locator('button:disabled').count()==2
                    assert c.locator('.returned:focus').count()==1
                    p.keyboard.press('Tab')
                    assert c.locator('input:focus').count()==1
                    c.locator('input[value="'+str(value)+'"]').check()
                    c.locator('button',has_text='Check my answer').click()
                    assert c.locator('details[open]').count()==1
                    assert c.locator('.verdict').inner_text().startswith('Supported')==success
                    check(p)
                    c.locator('input:not(:checked)').first.check()
                    assert c.locator('.verdict').is_hidden() and c.locator('.solution').is_hidden()
                    c.locator('.again').click()
                    assert c.locator('.solution').is_hidden()
            p.reload(wait_until='domcontentloaded')
            assert p.locator('.case:visible').get_attribute('id')=='isolation'
            p.locator('#month').click()
            assert 'Featured' in p.locator('#featured').inner_text()
            goto(p,'/collaborate/?topic=model')
            assert p.locator('#draft select').input_value()=='model'
            p.locator('#copy').click()
            assert not p.locator('#draft').evaluate('f=>f.checkValidity()')
            p.locator('textarea[name=proposal]').fill('Test contribution, local QA only.')
            p.locator('input[name=source]').fill('https://example.org/')
            p.locator('#copy').click()
            p.wait_for_function("document.querySelector('#draft [role=status]').textContent.length>0")
            assert 'mailto:' in p.locator('#mail').get_attribute('href')
            check(p)
        print('PASS',width,flush=True)
        context.close()
    p=b.new_page(java_script_enabled=False)
    p.route('**/*',lambda r:r.continue_() if r.request.url.startswith(host+'/') else r.abort())
    for path in paths:
        goto(p,path)
        assert p.locator('main a:visible').count()>=4
        if path=='/challenges/':
            assert p.locator('.case:visible').count()==6
            assert p.locator('.case details:visible').count()==18
    b.close()
server.shutdown()
assert not errors,errors[:5]
print('PASS 35 layouts, 48 decision paths, two draft checks and static fallbacks.')
