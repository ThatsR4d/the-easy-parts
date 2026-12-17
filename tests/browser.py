"""Cross-browser interaction and layout tests. Use Playwright with the desired engines installed."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json, sys, os, threading, tempfile, subprocess
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
root=Path(__file__).resolve().parents[1]
docs=root/'docs'
base=os.getenv('BASE_URL')
class Local(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
if not base:
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Local,directory=str(docs)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    base='http://127.0.0.1:%d/'%server.server_port
engines=sys.argv[1:] or ['chromium','webkit','firefox']
failures=[]
def check(p,path):
    def val(sel):return p.locator('#'+sel).inner_text()
    def click(sel):p.locator('#'+sel).click()
    def slide(id,n):p.locator('#'+id).evaluate('(e,n)=>{e.value=n;e.dispatchEvent(new Event("input"))}',n)
    def choose(id,n):p.locator('#'+id).select_option(index=n)
    def download(sel):
        with p.expect_download(timeout=8000) as info:p.locator(sel).first.click()
        return Path(info.value.path()).read_bytes()
    if path=='index.html':
        p.click('button.menu');assert p.locator('#nav').is_visible()
        p.locator('#nav a[href="#playbook"]').click()
        assert p.locator('#lessons details').count()==24
        p.fill('#query','iconoclastic');assert '1 of 24' in val('count').lower()
        p.locator('#lessons details:visible summary').first.click()
        p.fill('#query','')
        click('full');click('zoom');p.locator('#overview button[aria-label="Close"]').click()
        choose('point',3);click('restart')
        p.click('#brief summary');p.locator('#fields textarea').first.fill('Independent project')
        assert b'Independent project' in download('#download')
        slide('months',12);assert '10.0' in val('factor')
        click('method');assert p.locator('#sky-details').is_visible();p.keyboard.press('Escape')
        slide('speed',0);click('align')
        assert download('.opening a[download]').startswith(b'%PDF')
    elif path in ('archive/index.html','recording/index.html'):
        p.fill('#term','beyond Neptune' if path.startswith('archive') else 'Subaru')
        assert p.locator('article section:visible').count()>0
        p.fill('#term','');p.click('.chapter-links summary');p.locator('.chapter-links a').last.click()
        assert p.evaluate('location.hash.length')>1
    elif path=='research/index.html':
        assert '86 clean' in val('clean');slide('incidence',2);assert '5 clean' in val('clean')
    elif path=='guide/index.html':
        assert download('a[download]').startswith(b'%PDF')
    elif path=='sources/index.html':
        assert p.locator('.source').count()==24
        click('more');assert p.locator('.source').count()==48
        p.fill('#search','Foresight-SWE');assert p.locator('.source').count()>=1
        click('clear');p.select_option('#kind',label='Talks');assert str(p.evaluate("library.filter(r=>r[0]==='Talks').length")) in val('matches')
        choose('topic',1);click('clear')
        assert b'collection,topic,title' in download('a[download]')
    elif path=='labs/index.html':
        assert p.locator('.list a:visible').count()==24
        p.fill('#labsearch','webassembly' if 'WebAssembly' in p.inner_text('main') else 'Rust')
        assert 0<p.locator('.list a:visible').count()<24
        p.fill('#labsearch','')
        for b in p.locator('#filters button').all():
            b.click();assert p.locator('.list a:visible').count()>0
    elif path=='labs/ports.html':
        p.wait_for_function("document.querySelector('#match').innerText.includes('3 of 3')")
        click('flip');assert '2 of 3' in val('match') and '4 of 4' in val('scan')
        click('reset')
        for n,s in enumerate(['A','Café 東京','12-c/9'*19,'αβ 🚀']):
            p.fill('#payload',s);choose('level',n);p.wait_for_timeout(250)
            assert '3 of 3' in val('match'),(n,val('match'))
        p.fill('#payload','');p.wait_for_timeout(200);assert 'Enter' in val('match')
        click('reset')
    elif path=='labs/recovery.html':
        assert 'Send once' in val('verdict')
        click('edge');assert '1 of 162' in val('tally')
        click('audit');p.wait_for_function("document.querySelector('#checked').innerText.includes('disagreements')")
        assert val('checked')=='110,880 inputs · 21,097,440 histories · 0 disagreements',val('checked')
    elif path=='labs/threshold.html':
        slide('cut',98);assert [x.inner_text() for x in p.locator('#counts b').all()]==['37 / 120','35 / 120']
        slide('cut',99);assert [x.inner_text() for x in p.locator('#counts b').all()]==['26 / 120','29 / 120']
    elif path=='labs/math.html':
        assert val('total')=='95';choose('status',1);assert val('total')=='53';choose('status',2);assert val('total')=='14'
        click('earlier');assert val('total')=='8' and val('yr')=='2008'
    elif path=='labs/activity.html':
        for i in range(3):
            choose('view',i);p.locator('#data summary').first.click();assert p.locator('#data a:visible').count()
    elif path=='labs/flow.html':
        assert val('saved')=='21 h';slide('s',1);slide('p',0);assert val('saved')=='0 h'
    elif path=='labs/peers.html':
        assert val('disagree')=='1,676'
        choose('pair',2);assert val('disagree')=='1,862'
        for i in range(12):
            choose('tiny',i)
            for n in range(2):
                choose('priority',n)
                truth=p.evaluate("([i,m])=>Object.values(peersData.tests).flat()[i].truth[m]",[i,'TR'[n]])
                assert ('moves %d with %d'%tuple(truth) if truth else 'No feasible') in val('optima')
    elif path=='labs/selection.html':
        for i,expected in enumerate(['45','42','44','46','45','49']):
            choose('policy',i);assert val('grade')==expected
        assert '140.3' in val('next')
        for k,num in enumerate(['45','47.5','48.4','48.8','49'],1):
            slide('budget',k);assert val('grade')==num
    elif path=='labs/intent.html':
        for j in range(3):
            choose('format',j)
            for i in range(3):
                choose('purpose',i);assert val('answer')==('3 / 3' if i==0 else '4 / 4')
    elif path=='labs/labels.html':
        click('swap');assert '7 / 9' in val('numbers')
    elif path=='labs/keys.html':
        for i in ['job','boundary','enforce']:click(i)
    elif path=='labs/rollout.html':
        for i in ['both','mix','bridge','new']:click(i)
    elif path=='labs/upgrades.html':
        for i in ['threshold','tries']:slide(i,5)
    elif path=='labs/equipment.html':
        p.fill('#ids','TEST01\nTEST02');click('preview');assert p.is_enabled('#print')
        p.fill('#ids','TEST01\nTEST01');click('preview');assert not p.is_enabled('#print')
    elif path in ('labs/race.html','labs/options.html'):
        click('next');click('back');click('reset')
    elif path=='labs/catalog.html':
        p.fill('#query','Jules Verne');click('find');p.wait_for_timeout(220)
    elif path=='labs/tie.html':click('swap')
    elif path=='labs/east.html':click('arrival');click('reprint');click('reopen')
    elif path=='labs/keynote.html':click('play');click('end')
    elif path in ['labs/replay.html','labs/decision.html','labs/desk.html','labs/tuesdays.html']:
        p.locator('button:visible:enabled').nth(1).click()
    elif path=='tools/prompter.html':
        click('open')
        p.fill('#script','A short first take.\n\nNow the second paragraph.')
        click('use');click('go');p.wait_for_timeout(250);click('go')
        click('next');click('prev')
    elif path=='tools/compare.html':
        assert p.locator('#slots input[type=file]').count()>=2
        with tempfile.TemporaryDirectory() as folder:
            cuts=[]
            for i,color in enumerate(['navy','teal']):
                clip=Path(folder)/f'cut{i}.mp4'
                subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i','color=c='+color+':s=320x180:r=24:d=4','-c:v','libx264','-pix_fmt','yuv420p',str(clip)],check=True)
                cuts.append(clip)
            p.locator('#slots input[type=file]').first.set_input_files(cuts)
            click('begin');click('next')
            p.locator('#picks [data-id]').first.click()
            result=download("#save")
            assert b"cut0" not in result and len(json.loads(result)["clips"])==2
    else:raise AssertionError(path)
def exercise(b,engine):
    context=b.new_context(viewport={'width':390,'height':844},device_scale_factor=1,has_touch=True,**({} if engine=='firefox' else {'is_mobile':True}))
    p=context.new_page()
    p.set_default_timeout(4500)
    p.on('pageerror',lambda e:failures.append((engine,p.url.split('/')[-1],'JS',str(e)[:128])))
    p.on('dialog',lambda d:d.dismiss())
    files=list(sorted(docs.rglob('*.html')))
    if os.getenv('PAGES'):
        files=[docs/x for x in os.environ['PAGES'].split(',')]
    for f in files:
        path=f.relative_to(docs).as_posix()
        try:
            r=p.goto(base+path,timeout=20000)
            if r:assert r.ok,r.status
            p.wait_for_timeout(90)
            def layout(w):
                overflow=p.evaluate("Math.max(document.documentElement.scrollWidth,document.body.scrollWidth)-innerWidth")
                if overflow>2:failures.append((engine,path,'overflow',w,overflow))
            layout(390)
            if p.locator('.site-menu').count():
                p.locator('.site-menu summary').click()
                assert p.locator('.site-menu nav').is_visible()
                p.locator('.site-menu summary').click()
            check(p,path)
            for w in [320,375,412,768,1024,1280]:
                p.set_viewport_size({'width':w,'height':844})
                p.wait_for_timeout(30);layout(w)
            print(engine,path,'ok',flush=True)
        except Exception as ex:
            msg=(engine,path,str(ex)[:186],ex.__traceback__.tb_next.tb_lineno if ex.__traceback__.tb_next else '')
            failures.append(msg);print('FAIL',repr(msg),flush=True)
        p.set_viewport_size({'width':390,'height':844})
    context.close()
with sync_playwright() as playwright:
    for eng in engines:
        args={}
        if eng=='chromium':args=dict(executable_path=os.environ.get('CHROME'),args=['--disable-gpu'])
        b=getattr(playwright,eng).launch(**args)
        print(eng,b.version,flush=True)
        exercise(b,eng)
        b.close()
print('Problems',len(failures),flush=True)
for item in failures:print(item)
if failures:raise SystemExit(1)
