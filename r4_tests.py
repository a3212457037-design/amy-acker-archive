"""Regression cases for direct loads, filter reset, and a delayed search shortcut."""
import sys
sys.argv.append('local')
exec(open('test.py').read().split('def check(')[0])


def run(browser, pre):
    page=browser.new_page(viewport={'width':390,'height':844})
    page.set_default_timeout(15000)
    page.on('pageerror',lambda error: errs.append(str(error)))
    attempts, held = [], []
    block, failures, stall = '', 0, False

    def intercept(route):
        path=urlsplit(route.request.url).path
        if stall and path.startswith('/assets/data.'):
            held.append(route)
            return
        if block and path==block:
            attempts.append(path)
            if len(attempts)<=failures:
                return route.abort()
        local(route)

    def ready():
        page.wait_for_selector('header.menu-ready')
        page.wait_for_function("!document.querySelector('main[aria-busy]')")
        assert not errs,errs

    page.route('**/*',intercept)
    for path in ['/search/','/all-interviews/','/amy/6/']:
        src=Path('site'+pre+path+'index.html').read_text()
        urls=re.findall(r'<script defer src="(/assets/(?:data|start)\.[^"]+)"',src)
        assert len(urls)==(1 if path.startswith('/amy/') else 2)
        for block in urls:
            for failures in [1,2]:
                attempts.clear()
                page.goto(host+pre+path)
                if failures==2:
                    page.locator('#load-error button').wait_for()
                    assert page.locator('main h1').count()
                    page.locator('#load-error button').click()
                ready()
                assert len(attempts)==failures+1 and not page.locator('#load-error').count()
                if path=='/search/':
                    page.fill('#q','Root')
                    page.locator('a.match').first.wait_for()
                    assert int(page.locator('#counts').inner_text().split()[0])==144
                elif path=='/all-interviews/':
                    page.fill('#q','Root')
                    assert 0<int(page.locator('#counts').inner_text().split()[0])<493
                else:
                    assert page.locator('#compare').count()==1
    block=''
    print(pre or 'zh','cold start, retry and static fallback OK',flush=True)
    for who,total in [('amy',185),('james',109)]:
        base=host+pre+'/'+who+'/'
        def check_full():
            assert page.url==base,page.url
            assert page.locator('.chapter').count()==total
            assert page.locator('details.archive-text').count()==1
            assert page.locator('details.archive-text article').count()==total
        page.goto(base)
        ready()
        check_full()
        for i in [1,2]:
            page.locator('[data-topic]').nth(i).click()
            assert page.locator('details.archive-text').count()==0
            page.locator('[data-topic]').first.click()
            check_full()
        page.goto(base+'?q=Root')
        ready()
        page.fill('#term','')
        check_full()
        page.fill('#term','Root')
        assert not page.locator('details.archive-text').count()
        page.fill('#term','')
        check_full()
        page.locator('details.archive-text > summary').click()
        assert page.locator('details.archive-text[open] a').first.is_visible()

    page.goto(host+pre+'/')
    ready()
    stall=True
    page.keyboard.press('Control+k')
    page.wait_for_selector('main[aria-busy]')
    page.keyboard.press('Control+k')
    page.keyboard.press('Meta+k')
    assert len(held)==2 and not errs, (len(held),errs)
    stall=False
    for request in held:
        local(request)
    ready()
    page.wait_for_function("document.activeElement.id==='q'")
    assert page.url==host+pre+'/search/' and page.locator('#q').count()==1
    assert not errs,errs
    print(pre or 'zh','profile reset, clear, Ctrl+K and Cmd+K OK',flush=True)
    page.close()


with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.getenv('CHROME_PATH') or ('/tmp/chromium' if Path('/tmp/chromium').is_file() else None),args=['--no-sandbox'])
    for pre in ('','/en'):
        run(browser,pre)
    browser.close()
